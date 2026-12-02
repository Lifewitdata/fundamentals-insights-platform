"""Phase 5 — In-depth analysis. Run every query in sql/04_analysis/
and write the results to data/processed/analysis/ as CSVs, so the
insights report and the notebooks cite the same numbers.
Run: python -m src.analysis.run_analysis
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, PROJECT_ROOT, connect_db, logger, read_sql_file  # noqa: E402

log = logging.getLogger("fip.analysis")

QUERIES = [
    ("01_yoy", "01_yoy.sql"),
    ("02_sector_trends", "02_sector_trends.sql"),
    ("03_country_trends", "03_country_trends.sql"),
    ("04_outliers", "04_outliers.sql"),
    ("05_suspicious", "05_suspicious.sql"),
    ("06_top_movers", "06_top_movers.sql"),
    ("07_correlations", "07_correlations.sql"),
    ("08_debt_distribution", "08_debt_distribution.sql"),
]


def main():
    con = connect_db()
    out_dir = DATA_DIR / "processed" / "analysis"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fname in QUERIES:
        df = read_sql_file(con, PROJECT_ROOT / "sql" / "04_analysis" / fname)
        if df is not None:
            df.to_csv(out_dir / f"{name}.csv", index=False)
            log.info("%s: %s rows -> %s.csv", name, len(df), name)
    print(f"analysis results in {out_dir}")


if __name__ == "__main__":
    main()
