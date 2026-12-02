-- Restatements: how many company-metric-periods were filed twice?
-- The cleaning step keeps the latest filing only (see 03_fact_clean.sql).
SELECT s.cik, tag, CAST(ddate AS DATE) AS period_end, COUNT(*) AS filings
FROM bronze_num n JOIN sub_std s ON n.adsh = s.adsh
GROUP BY s.cik, tag, period_end HAVING COUNT(*) > 1
ORDER BY filings DESC, s.cik;
