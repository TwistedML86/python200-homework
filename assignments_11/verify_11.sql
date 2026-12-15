-- Check the raw weather records
SELECT
    COUNT(*) AS total_raw_rows,
    MAX(loaded_at) AS latest_loaded_at
FROM public.weather_raw;

-- Result: 366 rows.
-- Latest loaded_at: 2026-12-07 11:00:05.095897+00
-- Includes 365 weather days and one warmup test record.

-- Check the enriched records
SELECT
    COUNT(*) AS total_enriched_rows,
    MAX(enriched_at) AS latest_enriched_at,
    ROUND(
        100.0 * (
            SELECT COUNT(*)
            FROM public.weather_enriched
            WHERE good_for_running = TRUE
        ) / NULLIF(COUNT(*), 0),
        1
    ) AS percent_good_for_running
FROM public.weather_enriched;

-- Result: 366 rows.
-- Latest enriched_at: 2026-12-08 17:45:19.207121+00
-- Good for running: 53.8%.
-- Both tables have the same number of records.
-- Week 11 found no new dates to enrich.

-- Reflection:
-- I ran the pipeline again on December 15, and both
-- timestamps remained the same.
-- DEFAULT now() sets the timestamp when a new row is inserted.
-- The raw records already existed, so the upsert did not
-- change their original loaded_at timestamps.
-- The transform task skipped dates that were already enriched,
-- so the enriched_at timestamps remained unchanged.
--
-- I expected a little more than half of the days to be good
-- for running because Los Angeles generally has mild weather.
-- However, rain, wind, and high temperatures can affect
-- running conditions, so 53.8% seems reasonable to me.

