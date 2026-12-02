"""Phase 3 — Cleaning. The heart of the project.

- dim_company: messy names cleaned (lowercase, strip punctuation and
  suffixes like Inc/Ltd/Corp) via src.common.clean_company_name.
- dim_metric: every raw tag in the mapping, with its standard metric.
- fact_financials: tags mapped to standard metrics, restatements
  deduped keeping the LATEST filing per company/metric/period
  (ROW_NUMBER() OVER ... ORDER BY filed_date DESC, QUALIFY rn = 1),
  nulls flagged in a quality table rather than silently deleted.
Run: python -m src.transform.cleaning
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import (  # noqa: E402
    PROJECT_ROOT, clean_company_name, connect_db, load_mapping,
    load_metric_statements, load_yaml, logger, read_sql_file,
)

log = logging.getLogger("fip.cleaning")


def build_dimensions(con):
    mapping = load_mapping()
    statements = load_metric_statements()
    # Tag priority = position in the mapping list (first = preferred).
    # When two tags map to one metric for the same period, the fact
    # table keeps the preferred tag's latest filing, not an arbitrary one.
    con.execute("CREATE OR REPLACE TABLE dim_metric (metric_id INTEGER PRIMARY KEY, raw_tag VARCHAR, standard_metric VARCHAR, statement VARCHAR, priority INTEGER)")
    entries = []
    for std, info in load_yaml("metric_mapping.yaml").items():
        for pos, tag in enumerate(info["tags"]):
            entries.append((tag, std, info["statement"], pos))
    entries.sort(key=lambda e: e[0])
    rows = [(i + 1, tag, std, stmt, prio) for i, (tag, std, stmt, prio) in enumerate(entries)]
    con.executemany("INSERT INTO dim_metric VALUES (?, ?, ?, ?, ?)", rows)
    # dim_company: exactly one row per CIK — the latest filing's name.
    # CIK is the stable key: real SEC filings have no ticker, and a
    # messy name variant ("APPLE INC.") must not make two rows.
    subs = con.execute("""
        SELECT ticker, name, country, sector, industry, currency, cik FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY cik ORDER BY filed_date DESC) AS rn
            FROM sub_std) WHERE rn = 1""").fetchall()
    con.execute("CREATE OR REPLACE TABLE dim_company (company_id BIGINT PRIMARY KEY, cik VARCHAR, ticker VARCHAR, name_raw VARCHAR, name_clean VARCHAR, country VARCHAR, sector VARCHAR, industry VARCHAR, currency VARCHAR)")
    for ticker, name, country, sector, industry, currency, cik in sorted(subs, key=lambda r: str(r[6])):
        try:
            company_id = int(str(cik))
        except (TypeError, ValueError):
            company_id = abs(hash(str(cik))) % 10**9
        con.execute("INSERT INTO dim_company VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [company_id, str(cik), ticker, name, clean_company_name(name),
                     country, sector, industry, currency])
    log.info("dim_company: %s, dim_metric: %s",
             con.execute("SELECT COUNT(*) FROM dim_company").fetchone()[0], len(rows))


def build_fact(con):
    read_sql_file(con, PROJECT_ROOT / "sql" / "02_cleaning" / "03_fact_clean.sql")
    n = con.execute("SELECT COUNT(*) FROM fact_financials").fetchone()[0]
    restated = con.execute("SELECT COUNT(*) FROM fact_financials WHERE is_restated").fetchone()[0]
    log.info("fact_financials: %s rows, %s from restated filings", n, restated)


def main():
    con = connect_db()
    build_dimensions(con)
    build_fact(con)
    print(con.execute("SELECT COUNT(*) FROM fact_financials").fetchone())


if __name__ == "__main__":
    main()
