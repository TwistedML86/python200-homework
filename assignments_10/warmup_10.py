# --- ML vs. LLM in Pipelines ---
# Q1
# The ML classifier predicts whether a day's weather is good for running
# and provides a probability. It learned patterns from labeled weather data.
# The LLM writes a short recommendation using the weather and prediction.
# It is useful for turning the results into understandable language.
# If I swapped them, the LLM's prediction would not come from our trained
# classifier and could be inconsistent. Our ML classifier cannot write
# recommendations because it was trained to classify, not generate text.


# Q2
# 1. Date to day-of-week: I would use deterministic code because Python
# can calculate the weekday using exact calendar rules.

# 2. Job posting level: I would use an LLM because it can interpret
# the responsibilities and experience described in freeform text.

# 3. Customer churn: I would use a trained ML model because we have
# numeric features and labeled examples for it to learn from.

# 4. City names: For these known variations, I would use deterministic
# code with a dictionary that maps each name to "New York City".

# 5. Revenue total: I would use deterministic code because adding
# numbers is an exact calculation.

# Q3
# Incremental processing means processing only the new records
# instead of processing all the records again.
# If I processed all 365 records every time, I would make
# unnecessary API calls, increasing the cost and processing time.
# It could also overwrite previous recommendations with different
# results. By skipping dates that are already enriched, I can
# avoid unnecessary work and preserve the existing results.


# --- Prompt Design ---
# Q1
# Alternative system prompt:
# "Write exactly two sentences using the supplied weather and prediction.
# The first sentence must state whether the classifier recommends running.
# The second sentence must explain that prediction using the weather.
# Do not invent information or change the classifier's prediction."

# I would change validation to require exactly two sentences instead
# of one. I would also check that the first states the prediction
# and the second gives a reason based on the supplied weather.


# Q2
import time


def call_with_retry(client, messages, max_retries=3):
    for attempt in range(max_retries + 1):
        try:
            return client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
            )
        except Exception as error:
            print(f"Attempt {attempt + 1} failed: {error}")

            if attempt == max_retries:
                return None

            time.sleep(2)


# I would use this for temporary API problems, such as connection errors.
# It waits two seconds before trying again, instead of immediately
# stopping the pipeline. After the allowed retries, it returns None
# so the calling code can handle the failure.

