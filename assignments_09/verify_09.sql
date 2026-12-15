
-- Week 9: SQL Verification
-- Ricardo Santiz

-- Query 1: Row count and date range

SELECT
    COUNT(*) AS total_rows,
    MIN(date) AS earliest_date,
    MAX(date) AS latest_date
FROM weather_raw;

-- Result:
-- total_rows | earliest_date | latest_date
-- 366        | 2023-01-01    | 2026-12-07


-- Query 2: Missing values

SELECT COUNT(*) AS missing_rows
FROM weather_raw
WHERE temperature_2m_max IS NULL
   OR temperature_2m_min IS NULL
   OR precipitation_sum IS NULL
   OR wind_speed_10m_max IS NULL;

-- Result:
-- missing_rows
-- 0


-- Reflection:
-- My SQL results for the row count and date range
-- match my Python results from Step 4.
-- I expected 365 records for the year 2023.
-- However, I got 366 because I inserted an additional
-- test record during the warmup exercise on 2026-12-07.
-- This also explains why the latest date is 2026-12-07.
-- The second query returned 0 missing rows, meaning
-- all four weather columns contain values in every row.


