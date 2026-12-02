-- Balance sheet identity: Assets = Liabilities + Equity (2% tolerance).
-- Failures go to dq_issues; they are flagged, not deleted.
CREATE OR REPLACE TABLE dq_issues AS
SELECT company_id, fiscal_year, 'balance_sheet_identity' AS check_name,
       'consistency' AS dimension, 'high' AS severity,
       'Assets ' || total_assets || ' vs Liabilities+Equity ' || (total_liabilities + equity) AS details
FROM mart_company_year
WHERE total_assets IS NOT NULL AND total_liabilities IS NOT NULL AND equity IS NOT NULL
  AND ABS(total_assets - (total_liabilities + equity)) > 0.02 * total_assets
UNION ALL
SELECT company_id, fiscal_year, 'negative_equity', 'validity', 'high',
       'Equity is negative: ' || equity
FROM mart_company_year WHERE equity < 0
UNION ALL
SELECT company_id, fiscal_year, 'suspicious_jump', 'accuracy', 'medium',
       'Revenue YoY ' || ROUND(100 * revenue_yoy, 1) || '%'
FROM mart_company_year WHERE flag_suspicious;
