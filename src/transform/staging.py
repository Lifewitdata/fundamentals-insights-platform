"""Phase 2 — Staging. Load bronze Parquet into DuckDB bronze tables.

Sample mode reads data/sample/sub|num|tag_sample.parquet.
Full mode reads data/bronze/year=*/quarter=*/num.parquet (and sub/tag).
Counts are printed at each step so a missing file is obvious.
Run: python -m src.transform.staging --sample | --full
"""
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, connect_db, logger  # noqa: E402

log = logging.getLogger("fip.staging")


def normalize_num_dates(con):
    """Real SEC ddate is an integer YYYYMMDD; sample Parquet stores a
    DATE. Normalise once here so every later step sees a DATE.
    Also add the segments/coreg columns when missing (sample files do
    not have them): the fact table keeps only consolidated rows, which
    are the rows where segments IS NULL."""
    con.execute("""
        CREATE OR REPLACE TABLE bronze_num AS
        SELECT * EXCLUDE (ddate),
            CASE WHEN typeof(ddate) = 'BIGINT'
                 THEN strptime(CAST(ddate AS VARCHAR), '%Y%m%d')::DATE
                 ELSE CAST(ddate AS DATE) END AS ddate
        FROM bronze_num""")
    cols = [r[0] for r in con.execute("DESCRIBE bronze_num").fetchall()]
    if "segments" not in cols:
        con.execute("ALTER TABLE bronze_num ADD COLUMN segments VARCHAR")
    if "coreg" not in cols:
        con.execute("ALTER TABLE bronze_num ADD COLUMN coreg VARCHAR")


def stage_sample(con):
    sample = DATA_DIR / "sample"
    for name in ("sub", "num", "tag"):
        con.execute(f"CREATE OR REPLACE TABLE bronze_{name} AS "
                    f"SELECT * FROM read_parquet('{sample}/{name}_sample.parquet')")
        n = con.execute(f"SELECT COUNT(*) FROM bronze_{name}").fetchone()[0]
        log.info("bronze_%s: %s rows", name, n)
    normalize_num_dates(con)
    build_sub_std(con)


def stage_full(con):
    bronze = DATA_DIR / "bronze"
    for name in ("sub", "num", "tag"):
        pattern = str(bronze / "year=*" / "quarter=*" / f"{name}.parquet")
        con.execute(f"CREATE OR REPLACE TABLE bronze_{name} AS "
                    f"SELECT * FROM read_parquet('{pattern}')")
        n = con.execute(f"SELECT COUNT(*) FROM bronze_{name}").fetchone()[0]
        log.info("bronze_%s: %s rows", name, n)
    normalize_num_dates(con)
    build_sub_std(con)


# Real SEC sub.txt has no ticker, sector, or currency columns — only
# cik, name, sic, countryba, form, fy, fp, filed, period. The sample
# files do have them. sub_std normalises both shapes into one table
# so the cleaning layer never has to care which source it came from.
# Sector for real filings is approximated from the SIC code (first two
# digits); see docs/assumptions.md — it is approximate, not exact.
SIC_SECTOR = """CASE
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('13', '29') THEN 'Energy'
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('28', '80', '38') THEN 'Healthcare'
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('60', '61', '62', '63', '64', '65', '66', '67') THEN 'Financials'
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('73', '35', '36') THEN 'Technology'
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('48', '27', '78') THEN 'Communication Services'
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('20', '21', '22', '23', '25', '26', '30', '31', '32', '33', '34', '39', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59') THEN 'Consumer Discretionary'
    WHEN substr(CAST(sic AS VARCHAR), 1, 2) IN ('15', '16', '17', '37', '40', '41', '42', '44', '45', '47', '49') THEN 'Industrials'
    ELSE 'Other' END"""


def build_sub_std(con):
    cols = [r[0] for r in con.execute("DESCRIBE bronze_sub").fetchall()]
    if "ticker" in cols:
        con.execute("""
            CREATE OR REPLACE TABLE sub_std AS
            SELECT adsh, CAST(cik AS VARCHAR) AS cik, ticker, name,
                   country, sector, industry, currency, exchange,
                   CAST(filed_date AS DATE) AS filed_date,
                   CAST(period_end AS DATE) AS period_end,
                   fiscal_year, fiscal_period FROM bronze_sub""")
    else:
        con.execute(f"""
            CREATE OR REPLACE TABLE sub_std AS
            SELECT adsh, CAST(cik AS VARCHAR) AS cik, NULL AS ticker, name,
                   countryba AS country, {SIC_SECTOR} AS sector,
                   CAST(sic AS VARCHAR) AS industry, 'USD' AS currency,
                   NULL AS exchange,
                   strptime(CAST(filed AS VARCHAR), '%Y%m%d')::DATE AS filed_date,
                   strptime(CAST(period AS VARCHAR), '%Y%m%d')::DATE AS period_end,
                   fy AS fiscal_year, fp AS fiscal_period FROM bronze_sub""")
    log.info("sub_std: %s rows", con.execute("SELECT COUNT(*) FROM sub_std").fetchone()[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    con = connect_db()
    if args.full:
        stage_full(con)
    else:
        stage_sample(con)
    print(con.execute("SELECT COUNT(*) FROM bronze_num").fetchone())


if __name__ == "__main__":
    main()
