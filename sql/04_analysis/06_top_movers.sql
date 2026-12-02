-- Top movers and laggards by revenue YoY and by margin change.
SELECT ticker, sector, fiscal_year, revenue_yoy, net_margin,
       net_margin - LAG(net_margin) OVER (PARTITION BY company_id ORDER BY fiscal_year) AS margin_change_pp
FROM mart_company_year WHERE revenue_yoy IS NOT NULL ORDER BY revenue_yoy DESC;
