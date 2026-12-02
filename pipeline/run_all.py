"""Run the whole pipeline in one command.

  python pipeline/run_all.py --sample   # offline, synthetic sample (default test path)
  python pipeline/run_all.py --full --quarters 4   # SEC download, then everything
Steps: staging -> cleaning -> marts -> analysis -> quality.
Prints the row count at every layer so a failure is obvious.
"""
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import connect_db, logger  # noqa: E402
from src.transform import cleaning, marts, staging  # noqa: E402
from src.analysis import run_analysis  # noqa: E402
from src.quality import run_quality  # noqa: E402

log = logging.getLogger("fip.run_all")


def main():
    ap = argparse.ArgumentParser(description="Run the fundamentals pipeline")
    ap.add_argument("--sample", action="store_true", help="offline sample mode")
    ap.add_argument("--full", action="store_true", help="SEC download mode")
    ap.add_argument("--quarters", type=int, default=4)
    args = ap.parse_args()
    full = args.full
    if not full and not args.sample:
        args.sample = True  # sample is the default test path
    con = connect_db()
    if full:
        from src.ingestion import sec_ingest
        from src.common import load_settings
        settings = load_settings()
        for year, quarter in sec_ingest.quarter_list(args.quarters):
            sec_ingest.download_quarter(year, quarter, settings)
    staging.stage_sample(con) if not full else staging.stage_full(con)
    print("bronze_num:", con.execute("SELECT COUNT(*) FROM bronze_num").fetchone()[0])
    cleaning.build_dimensions(con)
    cleaning.build_fact(con)
    print("fact_financials:", con.execute("SELECT COUNT(*) FROM fact_financials").fetchone()[0])
    print("dim_company:", con.execute("SELECT COUNT(*) FROM dim_company").fetchone()[0])
    print("dim_metric:", con.execute("SELECT COUNT(*) FROM dim_metric").fetchone()[0])
    # run mart SQL directly on this connection
    from src.common import PROJECT_ROOT, read_sql_file
    for name in ("01_mart_company_year.sql", "02_mart_sector_year.sql", "03_mart_country_year.sql"):
        read_sql_file(con, PROJECT_ROOT / "sql" / "03_marts" / name)
    print("mart_company_year:", con.execute("SELECT COUNT(*) FROM mart_company_year").fetchone()[0])
    print("mart_sector_year:", con.execute("SELECT COUNT(*) FROM mart_sector_year").fetchone()[0])
    print("mart_country_year:", con.execute("SELECT COUNT(*) FROM mart_country_year").fetchone()[0])
    run_analysis.main()
    run_quality.main()
    print("pipeline done")


if __name__ == "__main__":
    main()
