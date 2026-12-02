-- Country trends: same ratios, never absolute revenue across currencies.
SELECT country, fiscal_year, n_companies, avg_net_margin,
       avg_debt_to_equity, avg_revenue_yoy
FROM mart_country_year ORDER BY country, fiscal_year;
