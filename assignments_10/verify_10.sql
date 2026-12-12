-- Query 1: Dates that have no enrichment
SELECT r.date
FROM public.weather_raw AS r
LEFT JOIN public.weather_enriched AS e
    ON r.date = e.date
WHERE e.date IS NULL
ORDER BY r.date;

-- Before running the transform:
-- 366 dates without enrichment.
-- First date: 2023-01-01
-- Last date: 2026-12-07
-- Includes 365 weather dates and one warmup test date.

-- After running the transform:
-- 0 dates without enrichment; no rows returned.

-- Query 2: Count good and not-good running days
SELECT good_for_running, COUNT(*) AS day_count
FROM public.weather_enriched
GROUP BY good_for_running;

-- Query 2 results:
-- false: 169 days
-- true: 197 days

-- Query 1 returned 366 dates before the transform and 0 afterward.
-- This shows every raw date now has a matching enrichment.
-- On the second Python run, incremental processing found no new dates
-- and skipped the model and LLM work.
-- Query 2 matches the 197 good days printed by Python.