-- mart_company_year: pivot long to wide, then margins and ratios.
-- One row per company-metric-year first: the LATEST period_end wins.
-- SUM would be wrong here — real SEC data has four quarter-ends per
-- year, and balance-sheet items are point-in-time stocks, not flows
-- to add up. (Revenue in SEC filings is year-to-date, so the latest
-- period's value is the full-year figure too.)
CREATE OR REPLACE TABLE mart_company_year AS
WITH latest AS (
    SELECT f.company_id, m.standard_metric, f.fiscal_year, f.value,
           ROW_NUMBER() OVER (
               PARTITION BY f.company_id, m.standard_metric, f.fiscal_year
               ORDER BY f.period_end DESC) AS rn
    FROM fact_financials f
    JOIN dim_metric m ON m.metric_id = f.metric_id
),
wide AS (
    SELECT f.company_id, c.ticker, c.name_clean, c.country, c.sector, c.currency,
           f.fiscal_year,
           MAX(CASE WHEN f.standard_metric = 'Revenue' THEN f.value END) AS revenue,
           MAX(CASE WHEN f.standard_metric = 'NetIncomeLoss' THEN f.value END) AS net_income,
           MAX(CASE WHEN f.standard_metric = 'Assets' THEN f.value END) AS total_assets,
           MAX(CASE WHEN f.standard_metric = 'Liabilities' THEN f.value END) AS total_liabilities,
           MAX(CASE WHEN f.standard_metric = 'LongTermDebt' THEN f.value END) AS total_debt,
           MAX(CASE WHEN f.standard_metric = 'StockholdersEquity' THEN f.value END) AS equity,
           MAX(CASE WHEN f.standard_metric = 'CashAndCashEquivalents' THEN f.value END) AS cash,
           MAX(CASE WHEN f.standard_metric = 'OperatingCashFlow' THEN f.value END) AS operating_cash_flow
    FROM latest f
    JOIN dim_company c ON c.company_id = f.company_id
    WHERE f.rn = 1
    GROUP BY f.company_id, c.ticker, c.name_clean, c.country, c.sector, c.currency, f.fiscal_year
),
ratios AS (
    SELECT *, net_income / NULLIF(revenue, 0) AS net_margin,
           total_debt / NULLIF(equity, 0) AS debt_to_equity,
           revenue / LAG(revenue) OVER (PARTITION BY company_id ORDER BY fiscal_year) - 1 AS revenue_yoy
    FROM wide
)
SELECT *, (revenue_yoy > 2.0 OR revenue_yoy < -0.8 OR equity < 0) AS flag_suspicious
FROM ratios;
