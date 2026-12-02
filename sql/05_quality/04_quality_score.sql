-- Quality score per company, 0-100.
-- score = 100 - 50*bs_fail_rate - 5*restatement_rate, rates 0-1.
-- Restatements cost little: re-filing the same period is normal in
-- SEC quarterly reporting. A company with no failures scores 100.
CREATE OR REPLACE TABLE dq_quality AS
WITH bs AS (
    SELECT company_id, COUNT(*) AS n_years
    FROM mart_company_year GROUP BY company_id
),
bsf AS (
    SELECT company_id, COUNT(*) AS bs_fails FROM dq_issues
    WHERE check_name = 'balance_sheet_identity' GROUP BY company_id
),
restated AS (
    SELECT company_id, COUNT(*) AS n_rows,
           SUM(CASE WHEN is_restated THEN 1 ELSE 0 END) AS n_restated
    FROM fact_financials GROUP BY company_id
)
SELECT c.company_id, c.ticker, c.sector, c.country,
       GREATEST(0, 100 - 50.0 * COALESCE(bsf.bs_fails, 0) / NULLIF(bs.n_years, 0)
                      - 5.0 * COALESCE(r.n_restated, 0) / NULLIF(r.n_rows, 0)) AS quality_score,
       COALESCE(bsf.bs_fails, 0) AS bs_fail_years,
       COALESCE(r.n_restated, 0) AS restated_rows
FROM dim_company c
LEFT JOIN bs ON bs.company_id = c.company_id
LEFT JOIN bsf ON bsf.company_id = c.company_id
LEFT JOIN restated r ON r.company_id = c.company_id;
