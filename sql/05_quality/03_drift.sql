-- Row-count drift: companies and rows per year. A sharp drop in a
-- year usually means a missing quarter, not a real change.
CREATE OR REPLACE TABLE dq_drift AS
SELECT fiscal_year, COUNT(DISTINCT company_id) AS n_companies,
       COUNT(*) AS n_rows,
       COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY fiscal_year) AS row_change
FROM fact_financials GROUP BY fiscal_year ORDER BY fiscal_year;
