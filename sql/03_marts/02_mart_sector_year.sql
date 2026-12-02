-- mart_sector_year: sector roll-up per year.
CREATE OR REPLACE TABLE mart_sector_year AS
SELECT sector, fiscal_year, COUNT(*) AS n_companies,
       SUM(revenue) AS total_revenue, AVG(revenue) AS avg_revenue,
       AVG(net_margin) AS avg_net_margin, MEDIAN(net_margin) AS median_net_margin,
       AVG(debt_to_equity) AS avg_debt_to_equity,
       AVG(revenue_yoy) AS avg_revenue_yoy
FROM mart_company_year GROUP BY sector, fiscal_year;
