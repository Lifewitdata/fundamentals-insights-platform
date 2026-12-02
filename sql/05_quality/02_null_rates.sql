-- Null rate per metric per year (from the fact table, before the mart).
CREATE OR REPLACE TABLE dq_null_rates AS
SELECT m.standard_metric, f.fiscal_year,
       COUNT(*) AS rows_total,
       SUM(CASE WHEN f.value IS NULL THEN 1 ELSE 0 END) AS rows_null
FROM fact_financials f JOIN dim_metric m ON m.metric_id = f.metric_id
GROUP BY m.standard_metric, f.fiscal_year;
