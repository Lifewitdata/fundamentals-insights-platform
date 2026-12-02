# Global Company Fundamentals Insights Platform

Leadership wants to compare companies, sectors, and countries using
financial statements — revenue, profit, debt, equity. The raw filings
are messy: restatements, hundreds of tags for the same metric,
inconsistent company names, and mixed fiscal year-ends. Nobody can
query them directly.

This project turns raw filings into a clean, layered, queryable
warehouse, then delivers a dashboard and a short insights report that
non-technical people can use.

Project 1 asked: is the data right? This project asks: what does the
data tell us?

## Architecture — bronze, silver, gold

```
SEC EDGAR bulk zips (sub / num / tag) ─┐
SEC companyfacts API                    ├─► data/raw/      (never edited)
yfinance fundamentals (global add-on) ──┘
World Bank macro (GDP, inflation) ─────┘
                    │
                    ▼
        data/bronze/*.parquet   (SEC-shaped, partitioned by year/quarter)
                    │  staging: SQL profiling, row counts, null rates
                    ▼
        data/silver/  dim_company, dim_metric, fact_financials (long)
                    │  cleaning: restatement dedup, tag mapping,
                    │  name cleaning, fiscal year, currency stored
                    ▼
        data/gold/  mart_company_year (wide, pivoted),
                    mart_sector_year, mart_country_year
                    │  analysis + quality in SQL
                    ▼
        dashboard (Streamlit, reads gold only)
        reports/insights_report.md
```

- **Bronze** is the raw filing shape, kept as it arrived.
- **Silver** is clean and long: one row per company, period, metric.
- **Gold** is wide and analysis-ready: one row per company and year,
  with margins, ratios, and year-on-year growth already calculated.
- The dashboard never recalculates business logic. It reads gold only.

## What is in the data

- **Main dataset:** SEC EDGAR Financial Statement Data Sets, US-listed
  companies, quarterly bulk files `sub.txt`, `num.txt`, `tag.txt`.
  Millions of rows in full mode.
- **Global add-on:** yfinance fundamentals for non-US tickers, plus
  World Bank country data (GDP, inflation) for context. SEC data alone
  is US-focused, so the word "global" rests on this add-on — see
  `docs/known_limitations.md`.
- **Companies in the sample:** 85 companies, 5 fiscal years
  (2020–2024), 6 sectors, 4 countries (United States, India, Japan,
  United Kingdom). The sample values are synthetic — realistic, but
  made up for testing the pipeline offline. Real filings come from the
  SEC download in full mode. Say that out loud in an interview.
- **One row, one metric:** the fact table is long. Revenue, Net
  Income, Total Assets, Total Liabilities, Total Debt, Equity, Cash,
  and Operating Cash Flow are the standard metrics. Hundreds of raw
  SEC tags map to these eight through `config/metric_mapping.yaml`.

## How to run it in VS Code

Sample mode first — no internet needed:

```
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python src/ingestion/generate_sample_fundamentals.py
python pipeline/run_all.py --sample
python -m pytest -q
streamlit run dashboard/app.py
```

Full mode — downloads SEC data (needs internet, takes a while):

```
python pipeline/run_all.py --full --quarters 4
```

That downloads the 4 most recent SEC quarters, converts them to
Parquet, and runs the same pipeline. Use `--quarters 8` or more for a
bigger run. Full mode was verified on one quarter (2025Q4):
3,832,977 bronze rows, 5,786 companies, 115,201 fact rows, 5,931
company-years, 3,119 dq_issues, average quality score 90.9.
See `docs/known_limitations.md`.

## Tests

```
python -m pytest -q
```

17 tests: restatement dedup keeps the latest filing, metric mapping,
name cleaning, pivot to wide, margin, debt-to-equity, YoY, balance
sheet identity, outlier flag, suspicious jump, currency stored not
converted, nulls flagged not deleted, thresholds from config, and
consolidated-rows-only (segment breakdowns excluded).

## In-depth findings (from the sample run)

The numbers below are measured from the actual sample run, not made
up. Read the full story in `reports/insights_report.md`.

- Energy margins spiked to 22.5% in 2022 (from 11.9% in 2020) while
  Technology margins dipped to 19.4% that year. Financials stayed
  the most profitable sector at about 25% every year.
- Median revenue growth was +9.3% across 340 company-years; the mean
  was +24.2% because a few extreme jumps pull it up. 2021 grew
  broadly; 2022 split the sectors (Energy median +59.9%, Technology
  median −6.6%).
- Five companies jumped over +685% in one year (Intel +1,085% in
  2022, GSK +1,008% in 2024, HDFC Bank +890% in 2023, McDonald's
  +854% in 2021, Sony +685% in 2022). Four of them fell 85–90% the
  next year — bad data, not growth. Reliance (+269% in 2022) and
  NVDA (+213% in 2023) stayed up and look real.
- Leverage differs by sector, not by year: median debt-to-equity
  1.07 for Financials vs 0.25 for Technology.
- Average data quality score 99.2 out of 100; 22 issues in total
  (13 suspicious jumps, 6 balance-sheet failures, 3 negative
  equity).

## How it scales to 100K companies

- Select only the columns you need; push filters down into the
  Parquet read, so DuckDB never scans the whole file.
- Load incrementally: a new quarter only, never a full reload.
- Parquet is columnar and partitioned by year and quarter.
- The same SQL runs on Snowflake or BigQuery with almost no change;
  the long fact table and the pivot are standard SQL. Spark would
  take the same bronze/silver/gold layers and run them distributed.

## Honest limitations

- SEC data covers US-listed companies only. "Global" here means the
  sample and the yfinance add-on add India, Japan, and the UK.
- Sample values are synthetic. Do not present them as real company
  results.
- Cross-country absolute values are in local currency. Comparisons
  across countries in this project use ratios, margins, and growth
  rates, not absolute revenue. Currency conversion is documented in
  `docs/assumptions.md` and not applied silently.
- Full SEC mode was run on one quarter (2025Q4) and verified —
  3,832,977 bronze rows, 5,786 companies, average quality score
  90.9. The full multi-quarter download was not run here.
- yfinance fundamentals were verified live on 2026-12-02: 10 of 10
  tickers fetched, 0 failed. The World Bank step uses a static
  sample file as a fallback if the API is unreachable.

## Files

- `config/` — settings, metric mapping, thresholds (all in config,
  none hard-coded in code)
- `src/ingestion/` — SEC bulk download, companyfacts API, yfinance
  fundamentals, World Bank, sample generator
- `src/transform/` — staging, cleaning, marts
- `src/analysis/` — analysis runner, writes CSVs to
  `data/processed/analysis/`
- `src/quality/` — quality checks, writes to `data/processed/quality/`
- `sql/` — every step as SQL, in order: 01 staging, 02 cleaning,
  03 marts, 04 analysis, 05 quality
- `pipeline/run_all.py` — the whole pipeline in one command
- `dashboard/` — Streamlit app, 3 views: Executive, Analyst,
  Data Quality
- `notebooks/` — EDA only: profiling and in-depth analysis
- `reports/insights_report.md` — 1–2 pages for non-technical readers
- `docs/` — data dictionary, assumptions, known limitations
- `tests/` — pytest
