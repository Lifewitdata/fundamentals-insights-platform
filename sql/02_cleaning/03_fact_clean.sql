-- fact_financials (long): one row per company, metric, period.
-- Restatement rule: ROW_NUMBER() over (company, metric, period)
-- ordered by filed_date DESC, keep rn = 1. The older filing is not
-- deleted silently — is_restated is TRUE when a period had >1 filing.
CREATE OR REPLACE TABLE fact_financials AS
WITH mapped AS (
    SELECT c.company_id, m.metric_id, m.standard_metric, m.statement,
           m.priority AS tag_priority,
           CAST(n.ddate AS DATE) AS period_end,
           s.fiscal_year, s.fiscal_period, n.value, s.currency, n.qtrs,
           n.adsh AS filing_id, CAST(s.filed_date AS DATE) AS filed_date
    FROM bronze_num n
    JOIN sub_std s ON n.adsh = s.adsh
    JOIN dim_company c ON c.cik = s.cik
    JOIN dim_metric m ON m.raw_tag = n.tag
    WHERE n.value IS NOT NULL
      AND n.uom IN ('USD', 'EUR', 'GBP', 'JPY', 'INR', 'CAD', 'CHF', 'AUD', 'CNY')
      -- Consolidated rows only: segments IS NULL. Every other row is a
      -- segment breakdown (by product, geography, equity component).
      -- Keeping them would pick an arbitrary segment as the total.
      AND (n.segments IS NULL OR n.segments = '')
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY company_id, standard_metric, period_end
        ORDER BY tag_priority ASC, qtrs DESC, filed_date DESC) AS rn,
        COUNT(*) OVER (
        PARTITION BY company_id, standard_metric, period_end) AS n_filings
    FROM mapped
)
SELECT company_id, metric_id, fiscal_year, fiscal_period, period_end,
       value, currency, filing_id, filed_date,
       (n_filings > 1) AS is_restated
FROM ranked WHERE rn = 1;
