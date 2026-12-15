# Video link: https://youtu.be/wKar49iDArQ

import os

from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client
from prefect import flow, task
from prefect.cache_policies import NO_CACHE


BASE_DIR = Path(__file__).resolve().parent


def get_client():
    # Used credenttial from assignment 9.
    load_dotenv(BASE_DIR.parent / "assignments_09" / ".env")

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY.")

    return create_client(url, key)


# Step 1: Incremental read
@task(cache_policy=NO_CACHE)
def read_unprocessed(supabase):
    raw = supabase.table("weather_raw").select("*").execute().data
    enriched = (
        supabase.table("weather_enriched")
        .select("date")
        .execute()
        .data
    )

    enriched_dates = {row["date"] for row in enriched}
    pending = [
        row for row in raw
        if row["date"] not in enriched_dates
    ]

    print("Raw records:", len(raw))
    print("Already enriched:", len(enriched))
    print("Records to process:", len(pending))

    return pending


# Step 2: ML transform
@task(cache_policy=NO_CACHE)
def classify_weather(records):
    from weather_model.classifier import WeatherClassifier

    if not records:
        print("No new records to classify.")
        return []

    classifier = WeatherClassifier(
        BASE_DIR / "models" / "weather_classifier.pkl"
    )
    predictions = classifier.predict(records)

    enriched = []
    for record, prediction in zip(records, predictions):
        enriched.append({
            "date": record["date"],
            "good_for_running": prediction.label == "good",
            "confidence": prediction.probability,
        })

    good_count = sum(row["good_for_running"] for row in enriched)
    probabilities = [row["confidence"] for row in enriched]

    print("Days classified as good:", good_count)
    print(
        "Good-day probability range:",
        f"{min(probabilities):.3f} to {max(probabilities):.3f}",
    )

    return enriched

def get_llm_client():
    from openai import OpenAI

    load_dotenv(BASE_DIR.parent / ".env")
    key = os.getenv("OPENAI_API_KEY")

    if not key:
        raise ValueError("Missing OPENAI_API_KEY in the root .env file.")

    return OpenAI(api_key=key)

# Step 3: Prepare the LLM prompt
SYSTEM_PROMPT = (
    "Write exactly one short sentence recommending whether to run "
    "based on the supplied classifier prediction and weather data. "
    "Follow the classifier's good/skip prediction and explain it using "
    "the supplied weather values. Do not invent conditions. "
    "The probability is the chance of a GOOD running day, "
    "not confidence in the predicted label. "
    "Temperatures are in Celsius, precipitation in mm, and wind in km/h."
)


def make_messages(weather, prediction):
    label = "good" if prediction["good_for_running"] else "skip"

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Date: {weather['date']}\n"
                f"Maximum temperature: {weather['temperature_2m_max']} C\n"
                f"Minimum temperature: {weather['temperature_2m_min']} C\n"
                f"Precipitation: {weather['precipitation_sum']} mm\n"
                f"Maximum wind speed: {weather['wind_speed_10m_max']} km/h\n"
                f"Classifier prediction: {label}\n"
                f"Probability of a good day: {prediction['confidence']:.3f}"
            ),
        },
    ]
@task(cache_policy=NO_CACHE)
def enrich_weather(records, predictions):
    if not predictions:
        return []

    client = get_llm_client()
    weather_by_date = {row["date"]: row for row in records}
    enriched = []

    for index, prediction in enumerate(predictions, start=1):
        weather = weather_by_date[prediction["date"]]
        row = prediction.copy()

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=make_messages(weather, prediction),
            )
            summary = response.choices[0].message.content

            if not summary or not summary.strip():
                raise ValueError("The LLM returned an empty recommendation.")

            row["llm_summary"] = summary.strip()

        except Exception as error:
            print(f"LLM error for {row['date']}: {error}")
            decision = "run" if row["good_for_running"] else "skip running"
            row["llm_summary"] = (
                f"The classifier recommends {decision}, "
                "but the LLM explanation is unavailable."
            )

        enriched.append(row)

        if index % 50 == 0 or index == len(predictions):
            print(f"Recommendations processed: {index}/{len(predictions)}")

    return enriched

# Step 4: Load
@task(cache_policy=NO_CACHE)
def load_enriched(supabase, records):
    if not records:
        print("No new enrichment records to load.")
        return

    result = (
        supabase.table("weather_enriched")
        .upsert(records, on_conflict="date")
        .execute()
    )
    print("Enrichment rows upserted:", len(result.data))

# Step 5: Verify
def verify_enriched(supabase):
    total = (
        supabase.table("weather_enriched")
        .select("*", count="exact", head=True)
        .execute()
    )

    samples = (
        supabase.table("weather_enriched")
        .select("date,good_for_running,confidence,llm_summary")
        .order("date")
        .limit(5)
        .execute()
    )

    good_days = (
        supabase.table("weather_enriched")
        .select("*", count="exact", head=True)
        .eq("good_for_running", True)
        .execute()
    )

    print("Total enriched rows:", total.count)
    print("Five sample rows:")
    for row in samples.data:
        print(row)

    print("Days good for running:", good_days.count)

@flow(log_prints=True)
def weather_flow():
    supabase = get_client()

    records = read_unprocessed(supabase)
    predictions = classify_weather(records)
    enriched = enrich_weather(records, predictions)
    load_enriched(supabase, enriched)

    verify_enriched(supabase)


if __name__ == "__main__":
    weather_flow()

# --- Evaluation of LLM summaries ---
# The January 4 summary is a strong example because it explains the skip
# prediction using the actual rainfall of 18.9 mm and the low probability
# of a good running day.
# The January 2 summary seems weaker because it says "definitely" and
# calls the conditions "ideal," which sounds too certain.
# The model's high probability does not guarantee ideal running conditions
# for every person. The LLM may have overstated the recommendation
# while trying to follow the classifier's prediction.

# --- Reflection ---
# My Week 9 weather data is for Los Angeles.
# If my classifier was trained on another city's weather, I would not
# assume it is equally accurate for Los Angeles without testing it.
# Different cities can have different weather patterns, so I would
# evaluate the model using labeled examples from Los Angeles.
# The LLM adds an explanation but does not change good_for_running
# or the probability produced by the classifier.
# This means an incorrect classifier prediction can still receive
# a convincing explanation, so clear wording does not prove accuracy.
# At 50,000 records, both API cost and processing time would concern me.
# I would keep incremental processing, measure costs, and consider
# batching requests and saving progress so interrupted runs waste less work.