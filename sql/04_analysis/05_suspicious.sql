-- Suspicious jumps: revenue YoY above +200% or below -80%,
-- negative equity, or margin moves over 20 points in a year.
-- These are flagged, not deleted: some are real (acquisitions).
SELECT ticker, sector, country, fiscal_year, revenue, revenue_yoy,
       net_margin, equity, flag_suspicious,
       LAG(revenue_yoy) OVER (PARTITION BY company_id ORDER BY fiscal_year) AS prev_yoy
FROM mart_company_year WHERE flag_suspicious ORDER BY revenue_yoy DESC;
