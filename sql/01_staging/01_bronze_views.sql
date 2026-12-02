-- Bronze views: one view per SEC file, with typed dates.
-- Bronze tables are created by src/transform/staging.py; these views
-- add the columns the cleaning layer expects.
CREATE OR REPLACE VIEW v_bronze_num AS
SELECT adsh, tag, version, CAST(ddate AS DATE) AS period_end,
       qtrs, uom, value, footnote
FROM bronze_num;
CREATE OR REPLACE VIEW v_bronze_sub AS
SELECT adsh, cik, ticker, name, country, sector, industry, currency,
       CAST(filed_date AS DATE) AS filed_date,
       CAST(period_end AS DATE) AS period_end,
       fiscal_year, fiscal_period
FROM bronze_sub;
