"""Phase 6 — Data quality layer (links back to Project 1).

- Balance sheet identity: Assets = Liabilities + Equity (2% tolerance).
- Null rate per metric per year.
- Row-count drift between quarters/years.
- Quality score per company (see docs/scoring.md for the formula).
Writes dq_issues and dq_quality, and CSVs to data/processed/quality/.
Run: python -m src.quality.run_quality
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, PROJECT_ROOT, connect_db, logger, read_sql_file  # noqa: E402

log = logging.getLogger("fip.quality")


def main():
    con = connect_db()
    out_dir = DATA_DIR / "processed" / "quality"
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname in ("01_balance_sheet.sql", "02_null_rates.sql", "03_drift.sql", "04_quality_score.sql"):
        read_sql_file(con, PROJECT_ROOT / "sql" / "05_quality" / fname)
        log.info("ran %s", fname)
    for table in ("dq_issues", "dq_quality"):
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        log.info("%s: %s rows", table, n)
        con.execute(f"SELECT * FROM {table}").fetchdf().to_csv(out_dir / f"{table}.csv", index=False)
    avg = con.execute("SELECT ROUND(AVG(quality_score), 1) FROM dq_quality").fetchone()[0]
    print(f"dq_issues: {con.execute('SELECT COUNT(*) FROM dq_issues').fetchone()[0]}, avg quality score: {avg}")


if __name__ == "__main__":
    main()
