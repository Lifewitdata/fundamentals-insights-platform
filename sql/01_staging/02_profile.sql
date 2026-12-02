-- Profiling: run this before cleaning. Know what is wrong first.
SELECT 'bronze_num rows' AS check_name, COUNT(*) AS value FROM bronze_num
UNION ALL SELECT 'bronze_sub rows', COUNT(*) FROM bronze_sub
UNION ALL SELECT 'distinct companies', COUNT(DISTINCT ticker) FROM bronze_sub
UNION ALL SELECT 'distinct tags', COUNT(DISTINCT tag) FROM bronze_num
UNION ALL SELECT 'null values in num', COUNT(*) FROM bronze_num WHERE value IS NULL
UNION ALL SELECT 'distinct period ends', COUNT(DISTINCT ddate) FROM bronze_num;
SELECT CAST(ddate AS DATE) AS period_end, COUNT(*) AS rows,
       COUNT(DISTINCT adsh) AS filings
FROM bronze_num GROUP BY period_end ORDER BY period_end;
SELECT tag, COUNT(*) AS rows, ROUND(100.0 * SUM(CASE WHEN value IS NULL THEN 1 ELSE 0 END) / COUNT(*), 2) AS null_pct,
       MIN(value) AS min_value, MAX(value) AS max_value
FROM bronze_num GROUP BY tag ORDER BY rows DESC;
