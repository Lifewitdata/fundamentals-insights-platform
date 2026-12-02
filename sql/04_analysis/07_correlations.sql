-- Revenue vs net income correlation, overall and by sector.
SELECT 'overall' AS sector, CORR(revenue, net_income) AS corr_revenue_net_income,
       COUNT(*) AS n FROM mart_company_year
UNION ALL
SELECT sector, CORR(revenue, net_income), COUNT(*) FROM mart_company_year
GROUP BY sector ORDER BY sector;
