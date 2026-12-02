# Data dictionary

## dim_company — one row per company

| Column | Type | Meaning | Source |
|---|---|---|---|
| company_id | BIGINT | Internal id, 100000 + row number | Generated in cleaning |
| cik | VARCHAR | SEC Central Index Key | sub.txt |
| ticker | VARCHAR | Exchange ticker, e.g. AAPL, TCS.NS | sub.txt |
| name_raw | VARCHAR | Company name as filed | sub.txt |
| name_clean | VARCHAR | Lowercased, punctuation and suffixes removed | Cleaning |
| country | VARCHAR | Country of listing | sub.txt / tickers list |
| sector | VARCHAR | Sector, e.g. Technology | sub.txt |
| industry | VARCHAR | Industry (same as sector in the sample) | sub.txt |
| currency | VARCHAR | Reporting currency, e.g. USD, INR | sub.txt |

## dim_metric — one row per raw tag

| Column | Type | Meaning | Source |
|---|---|---|---|
| metric_id | INT | Internal id | Generated |
| raw_tag | VARCHAR | SEC tag, e.g. Revenues | tag.txt / mapping |
| standard_metric | VARCHAR | One of 8 standard metrics | metric_mapping.yaml |
| statement | VARCHAR | income / balance_sheet / cash_flow | metric_mapping.yaml |
| priority | INT | Position in the mapping list, 0 = preferred tag | metric_mapping.yaml |

## fact_financials — long, one row per company, metric, period

| Column | Type | Meaning |
|---|---|---|
| company_id | BIGINT | Links to dim_company |
| metric_id | INT | Links to dim_metric |
| fiscal_year | INT | Standard fiscal year |
| fiscal_period | VARCHAR | FY in the sample, Q1–Q4 in full SEC data |
| period_end | DATE | Last day of the period |
| value | DOUBLE | Amount, in the company's currency (millions in the sample) |
| currency | VARCHAR | Currency of the value |
| filing_id | VARCHAR | Filing the row came from |
| filed_date | DATE | When that filing was filed |
| is_restated | BOOLEAN | TRUE if this period was filed more than once |

## mart_company_year — wide, one row per company-year

revenue, net_income, total_assets, total_liabilities, total_debt,
equity, cash, operating_cash_flow (all DOUBLE, local currency),
net_margin = net_income / revenue, debt_to_equity = total_debt /
equity, revenue_yoy = revenue / prior-year revenue − 1,
flag_suspicious = revenue_yoy over +200% or under −80%, or equity < 0.

## dq_issues — one row per problem found

company_id, fiscal_year, check_name, dimension, severity, details.

## dq_quality — one row per company

company_id, ticker, sector, country, quality_score (0–100),
bs_fail_years, restated_rows. See docs/scoring.md for the formula —
it is in the SQL file sql/05_quality/04_quality_score.sql.
