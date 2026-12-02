-- Outliers: z-score of net margin within sector-year, percentile
-- rank, and IQR bounds. The threshold is 3.0, matching
-- config/thresholds.yaml.
SELECT ticker, sector, fiscal_year, net_margin, revenue_yoy,
       (net_margin - AVG(net_margin) OVER (PARTITION BY sector, fiscal_year))
         / NULLIF(STDDEV(net_margin) OVER (PARTITION BY sector, fiscal_year), 0) AS margin_zscore,
       PERCENT_RANK() OVER (PARTITION BY sector, fiscal_year ORDER BY net_margin) AS margin_pct_rank,
       NTILE(4) OVER (PARTITION BY sector, fiscal_year ORDER BY net_margin) AS margin_quartile
FROM mart_company_year WHERE net_margin IS NOT NULL
ORDER BY ABS(margin_zscore) DESC;
