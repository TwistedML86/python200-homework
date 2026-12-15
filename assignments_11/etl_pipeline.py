# Video link: https://youtu.be/4qVKFRATdvM

import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from openai import OpenAI
from prefect import flow, task, get_run_logger
from prefect.cache_policies import NO_CACHE
from supabase import create_client

from weather_model.classifier import WeatherClassifier


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "assignments_09" / ".env")


def get_client():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY.")

    return create_client(url, key)
# Step 1: Get the weather data
@task(retries=2, retry_delay_seconds=10, cache_policy=NO_CACHE)
def extract():
    logger = get_run_logger()

    url = "https://archive-api.open-meteo.com/v1/archive"
    features = [
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_sum",
        "wind_speed_10m_max",
    ]

    params = {
        "latitude": 34.05,
        "longitude": -118.24,
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "daily": ",".join(features),
        "timezone": "America/Los_Angeles",
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    daily = response.json()["daily"]

    records = []
    for index, date in enumerate(daily["time"]):
        record = {"date": date}
        for feature in features:
            record[feature] = daily[feature][index]
        records.append(record)

    logger.info("Weather records extracted: %s", len(records))
    return records

# Step 2: Save the raw weather data
@task(retries=2, retry_delay_seconds=5, cache_policy=NO_CACHE)
def load_raw(records):
    logger = get_run_logger()

    if not records:
        logger.info("No raw records to load.")
        return

    supabase = get_client()
    supabase.table("weather_raw").upsert(
        records, on_conflict="date"
    ).execute()

    logger.info("Raw weather records upserted: %s", len(records))

# Step 3: Process dates that are not enriched yet
@task(cache_policy=NO_CACHE)
def transform(records):
    logger = get_run_logger()
    supabase = get_client()

    result = supabase.table("weather_enriched").select("date").execute()
    enriched_dates = {row["date"] for row in result.data}

    pending = [
        record for record in records
        if record["date"] not in enriched_dates
    ]

    logger.info("Raw records received: %s", len(records))
    logger.info("Records to process: %s", len(pending))

    if not pending:
        logger.info("No new dates. Skipping the model and LLM.")
        return []

    classifier = WeatherClassifier(
        BASE_DIR / "models" / "weather_classifier.pkl"
    )
    predictions = classifier.predict(pending)

    client = OpenAI()
    enriched_records = []

    for index, (record, prediction) in enumerate(
        zip(pending, predictions), start=1
    ):
        good_for_running = prediction.label == "good"
        decision = "run" if good_for_running else "skip running"

        prompt = (
            f"Date: {record['date']}. "
            f"Maximum temperature: {record['temperature_2m_max']} C. "
            f"Minimum temperature: {record['temperature_2m_min']} C. "
            f"Precipitation: {record['precipitation_sum']} mm. "
            f"Maximum wind speed: {record['wind_speed_10m_max']} km/h. "
            f"The classifier recommends: {decision}. "
            f"Probability of a good running day: {prediction.probability:.1%}."
        )

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Write one sentence explaining the running "
                            "recommendation using the provided weather. "
                            "Follow the classifier's decision. "
                            "Do not invent facts or guarantee safety."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
            )
            summary = response.choices[0].message.content

            if not summary or not summary.strip():
                raise ValueError("The LLM returned an empty summary.")

            summary = summary.strip()

        except Exception as error:
            logger.warning(
                "LLM recommendation failed for %s: %s",
                record["date"],
                error,
            )
            summary = (
                f"The classifier recommends {decision}, "
                "but the LLM explanation is unavailable."
            )

        enriched_records.append(
            {
                "date": record["date"],
                "good_for_running": good_for_running,
                "confidence": float(prediction.probability),
                "llm_summary": summary,
            }
        )

        if index % 50 == 0 or index == len(pending):
            logger.info(
                "Recommendations processed: %s/%s", index, len(pending)
            )

    return enriched_records

# Step 4: Save the enriched weather data
@task(retries=2, retry_delay_seconds=5, cache_policy=NO_CACHE)
def load_enriched(enrichment_records):
    logger = get_run_logger()

    if not enrichment_records:
        logger.info("No new enrichment records to load.")
        return

    supabase = get_client()
    supabase.table("weather_enriched").upsert(
        enrichment_records, on_conflict="date"
    ).execute()

    logger.info(
        "Enrichment records upserted: %s", len(enrichment_records)
    )

# Run the four steps in order
@flow(log_prints=True)
def weather_flow():
    logger = get_run_logger()

    records = extract()
    load_raw(records)
    enriched_records = transform(records)
    load_enriched(enriched_records)

    logger.info(
        "Pipeline completed. Raw records: %s. New enrichment records: %s.",
        len(records),
        len(enriched_records),
    )


if __name__ == "__main__":
    weather_flow()

