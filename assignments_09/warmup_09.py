import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client
from datetime import date
from calendar import monthrange


#-----------------------
# Q1
# Supabase needs my project URL and API key to connect.
# I can find these in my project's connection/API settings.
# I keep them in a .env file instead of hardcoding them so I
# do not accidentally share the credentials with my Python code.
# My .env file is ignored by Git.

# --- Supabase Connection ---
# Q2
def get_client():
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError(
            "Missing SUPABASE_URL or SUPABASE_KEY in assignments_09/.env"
        )

    return create_client(url, key)
# ----------------------------
# Q3
# Row Level Security (RLS) controls which rows each user can access.
# We disabled it for this course to simplify the database exercises.
# I would keep it enabled in a private journal app so each user
# could only access their own entries, not another user's records.

# -------------------------
# Running this function twice on the same day causes a duplicate
# primary key error because the date already exists.
# To make it safe to repeat, I could replace .insert(record)
# with .upsert(record, on_conflict="date").

# --- supabase-py CRUD ---
# Q1
def insert_test_record(supabase):
    record = {
        "date": date.today().isoformat(),
        "temperature_2m_max": 22.0,
        "temperature_2m_min": 12.0,
        "precipitation_sum": 0.0,
        "wind_speed_10m_max": 15.0,
    }

    result = supabase.table("weather_raw").insert(record).execute()
    print("Inserted test record:", result.data)

# Q2
def get_records_by_date_range(supabase, start, end):
    result = (
        supabase.table("weather_raw")
        .select("*")
        .gte("date", start)
        .lte("date", end)
        .execute()
    )
    return result.data

# Q3
# Insert adds a new row. I would use it for a new weather date
# that should not already exist.
# Upsert adds a new row or updates a matching existing row.
# I would use it when loading weather data again so existing
# dates are updated instead of causing duplicate key errors.

def safe_upsert(supabase, records):
    result = (
        supabase.table("weather_raw")
        .upsert(records, on_conflict="date")
        .execute()
    )
    print("Rows affected:", len(result.data))

# --- Idempotency ---
# Q1
# Idempotency means repeating an operation gives the same final
# result as running it once. This matters because a pipeline
# may need to restart after an error.
# For example, if it inserts 100 weather records and crashes,
# restarting with insert would cause duplicate date errors.
# Upsert lets it update existing dates and add missing dates
# without creating duplicate rows.
#-------------------------------

if __name__ == "__main__":
    supabase = get_client()
    result = supabase.table("weather_raw").select("*").limit(1).execute()
    print("Connection successful!")
    print("Rows returned:", result.data)
        # Already ran the test insert successfully.
    # insert_test_record(supabase)

    today = date.today()
    start = today.replace(day=1)
    end = today.replace(
        day=monthrange(today.year, today.month)[1]
    )

    records = get_records_by_date_range(
        supabase, start.isoformat(), end.isoformat()
    )

    print("Records in date range:", records)
    safe_upsert(supabase, records)

