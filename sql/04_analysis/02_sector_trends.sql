-- Sector trends: growth, margin, leverage by year.
SELECT sector, fiscal_year, n_companies, total_revenue, avg_net_margin,
       median_net_margin, avg_debt_to_equity, avg_revenue_yoy
FROM mart_sector_year ORDER BY sector, fiscal_year;
