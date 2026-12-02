-- mart_country_year: country roll-up per year.
-- Absolute revenue is in local currency, so this mart is for counts
-- and ratios only — never compare absolute revenue across countries.
CREATE OR REPLACE TABLE mart_country_year AS
SELECT country, currency, fiscal_year, COUNT(*) AS n_companies,
       SUM(revenue) AS total_revenue_local_currency,
       AVG(net_margin) AS avg_net_margin,
       AVG(debt_to_equity) AS avg_debt_to_equity,
       AVG(revenue_yoy) AS avg_revenue_yoy
FROM mart_company_year GROUP BY country, currency, fiscal_year;
