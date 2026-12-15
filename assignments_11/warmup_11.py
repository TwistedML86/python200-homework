# --- Prefect Orchestration ---
# Q1
# A task is one tracked piece of work, such as calling an API or
# writing records to a database.
# A flow coordinates the tasks and controls their order.
# I would keep a simple Celsius-to-Fahrenheit helper as a normal
# function because it is a small calculation with no external I/O.
# Tracking it separately would add overhead without much benefit.

# Q2
# @task(retries=3, retry_delay_seconds=30)

# Q3
# I would open the failed flow run in the Prefect UI and click
# the transform task. I would check its logs and error traceback
# to see what failed and which line caused the problem.
# I would also check whether the error came from the model,
# the API call, or the data being processed.
# The load_enriched task did not run because transform failed.

# --- Production Patterns ---
# Q1
# raise_for_status() raises an exception when the API returns an HTTP
# error, such as 500. Prefect can then retry the task if retries are set.
# If the task still fails, the exception stops this flow before
# the later tasks run.
# Printing "error" alone does not stop the function or tell Prefect
# that the task failed. Later steps could run with missing or bad data.

# Q2
# Upsert uses the date to check whether a row already exists.
# When I restart the pipeline, it updates matching dates and adds
# missing dates instead of creating duplicates.
# Plain insert would try to add the same dates again and cause
# a duplicate primary key error because date must be unique.

# Q3
from prefect import task, get_run_logger


@task
def log_enrichment(enrichment_records: list):
    get_run_logger().info(
        "Enrichment records upserted: %s", len(enrichment_records)
    )


# Q4
# I would check which dates are already enriched before calling the LLM.
# This avoids paying for the same dates again and saves time.
# Upsert prevents duplicate rows, but it does not prevent repeated API calls.
# The LLM could also give a different summary when processing the same day again.