-- Revenue YoY per company-year (LAG window function).
SELECT company_id, ticker, sector, country, fiscal_year, revenue,
       revenue_yoy, net_margin, debt_to_equity, flag_suspicious
FROM mart_company_year ORDER BY ticker, fiscal_year;
