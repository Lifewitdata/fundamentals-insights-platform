-- Debt-to-equity distribution by sector (quantiles).
SELECT sector,
       COUNT(*) AS n,
       QUANTILE_CONT(debt_to_equity, 0.25) AS q1,
       QUANTILE_CONT(debt_to_equity, 0.5) AS median_de,
       QUANTILE_CONT(debt_to_equity, 0.75) AS q3,
       MAX(debt_to_equity) AS max_de,
       AVG(debt_to_equity) AS avg_de
FROM mart_company_year WHERE debt_to_equity IS NOT NULL AND debt_to_equity > 0
GROUP BY sector ORDER BY median_de DESC;
