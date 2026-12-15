# Video link: https://youtu.be/cBPg1XhStNs

import requests
from warmup_09 import get_client


# Step 1: Extract
def extract_weather():
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": 34.0522,
        "longitude": -118.2437,
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
        ],
        "timezone": "America/Los_Angeles",
        "temperature_unit": "celsius",
        "precipitation_unit": "mm",
        "wind_speed_unit": "kmh",
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    data = response.json()

    daily = data["daily"]
    print("City: Los Angeles")
    print("Daily records received:", len(daily["time"]))
    print("Date range:", daily["time"][0], "to", daily["time"][-1])
    print("Units:", data["daily_units"])

    return data

# Step 2: Transform
# I expected 365 records because 2023 was not a leap year.
# The API returned 365 records.
# A different count could mean an incomplete date range
# or missing daily data.
def transform_weather(data):
    daily = data["daily"]
    records = []

    for i, day in enumerate(daily["time"]):
        record = {
            "date": day,
            "temperature_2m_max": daily["temperature_2m_max"][i],
            "temperature_2m_min": daily["temperature_2m_min"][i],
            "precipitation_sum": daily["precipitation_sum"][i],
            "wind_speed_10m_max": daily["wind_speed_10m_max"][i],
        }
        records.append(record)

    print("Records transformed:", len(records))
    print("First record:", records[0])
    print("Last record:", records[-1])

    return records
#-----------------------------------------------
# I ran the pipeline again, and the total stayed at 366 rows:
# 365 weather records from 2023 and one warmup test record.
# This confirms the load is idempotent for the same input:
# upserting by date updates existing rows without adding duplicates.
#----------------------------------------------

# Step 3: Load
def load_weather(supabase, records):
    result = (
        supabase.table("weather_raw")
        .upsert(records, on_conflict="date")
        .execute()
    )
    print("Weather rows upserted:", len(result.data))

# Step 4: Verify
def verify_weather(supabase):
    total = (
        supabase.table("weather_raw")
        .select("*", count="exact", head=True)
        .execute()
    )
    earliest = (
        supabase.table("weather_raw")
        .select("date")
        .order("date")
        .limit(1)
        .execute()
    )
    latest = (
        supabase.table("weather_raw")
        .select("date")
        .order("date", desc=True)
        .limit(1)
        .execute()
    )
    july_fourth = (
        supabase.table("weather_raw")
        .select("*")
        .eq("date", "2023-07-04")
        .execute()
    )

    print("Total rows in weather_raw:", total.count)
    print("Earliest date:", earliest.data[0]["date"])
    print("Latest date:", latest.data[0]["date"])
    print("July 4 record:", july_fourth.data)


if __name__ == "__main__":
    data = extract_weather()
    records = transform_weather(data)
    supabase = get_client()
    load_weather(supabase, records)
    verify_weather(supabase)
