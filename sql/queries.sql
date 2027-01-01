-- Questions about the simulated calls.
-- Build the database first:  python src/load_db.py
-- Then run this file:        sqlite3 -box results/calls.db < sql/queries.sql

-- 1. What is the pass rate for each scenario, before and after the prompt fix?
-- passed is 1 or 0, so its average is the pass rate. Times 100 makes it a percentage.
-- FILTER keeps only the calls we want in that column.
SELECT
    test_id,
    name,
    COUNT(*) FILTER (WHERE prompt = 'before')                  AS calls_before,
    ROUND(100 * AVG(passed) FILTER (WHERE prompt = 'before'))  AS pass_pct_before,
    COUNT(*) FILTER (WHERE prompt = 'after')                   AS calls_after,
    ROUND(100 * AVG(passed) FILTER (WHERE prompt = 'after'))   AS pass_pct_after
FROM calls
GROUP BY test_id
ORDER BY test_id;

-- 2. What is the most common reason for failure?
-- Each failed check has one category, chosen by the judge from a fixed list.
SELECT
    category,
    COUNT(*) AS failed_checks
FROM checks
WHERE passed = 0
GROUP BY category
ORDER BY failed_checks DESC;

-- 3. How many turns does a call take on average, before and after the prompt fix?
-- One turn is one bot reply.
SELECT
    prompt,
    COUNT(*)             AS calls,
    ROUND(AVG(turns), 1) AS avg_turns
FROM calls
GROUP BY prompt
ORDER BY prompt DESC;     -- Z to A, so 'before' comes first
