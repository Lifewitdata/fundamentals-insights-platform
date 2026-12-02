"""Phase 4 — Marts. Pivot long to wide, calculate margins and ratios.

mart_company_year: one row per company-year, revenue, net income,
assets, liabilities, debt, equity, cash, operating cash flow,
net_margin, debt_to_equity, revenue_yoy, flag_suspicious.
mart_sector_year / mart_country_year: the same, rolled up.
Run: python -m src.transform.marts
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import PROJECT_ROOT, connect_db, logger, read_sql_file  # noqa: E402

log = logging.getLogger("fip.marts")


def main():
    con = connect_db()
    for name in ("01_mart_company_year.sql", "02_mart_sector_year.sql", "03_mart_country_year.sql"):
        read_sql_file(con, PROJECT_ROOT / "sql" / "03_marts" / name)
        log.info("built %s", name)
    for table in ("mart_company_year", "mart_sector_year", "mart_country_year"):
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        log.info("%s: %s rows", table, n)
    print(con.execute("SELECT COUNT(*) FROM mart_company_year").fetchone())


if __name__ == "__main__":
    main()
