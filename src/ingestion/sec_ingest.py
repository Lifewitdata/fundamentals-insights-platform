"""Phase 1 — Ingestion. Download SEC Financial Statement Data Sets.

Each quarterly zip holds sub.txt, num.txt, tag.txt (tab-separated).
Converted to Parquet partitioned by year/quarter; raw zips stay untouched
in data/raw/ and the script is safe to re-run (existing Parquet is skipped
unless --force). Run:
  python -m src.ingestion.sec_ingest --quarters 4
  python -m src.ingestion.sec_ingest --quarters 4 --force
The SEC asks for a User-Agent with a contact email; set it in
config/settings.yaml (sec.user_agent) before a real run.
"""
import argparse
import io
import logging
import sys
import zipfile
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, load_settings, logger  # noqa: E402

log = logging.getLogger("fip.sec_ingest")


def quarter_list(n, latest=(2025, 4)):
    """Most recent n quarters, newest first, as (year, quarter) tuples."""
    out, y, q = [], latest[0], latest[1]
    for _ in range(n):
        out.append((y, q))
        q -= 1
        if q == 0:
            q, y = 4, y - 1
    return out


def download_quarter(year, quarter, settings, force=False):
    raw_dir = DATA_DIR / "raw"
    bronze_dir = DATA_DIR / "bronze" / f"year={year}" / f"quarter={quarter}"
    out = {name: bronze_dir / f"{name}.parquet" for name in ("sub", "num", "tag")}
    if not force and all(p.exists() for p in out.values()):
        log.info("%sQ%s already converted, skipping", year, quarter)
        return "skipped"
    url = f"{settings['sec']['base_url']}{year}q{quarter}.zip"
    headers = {"User-Agent": settings["sec"]["user_agent"],
               "Accept-Encoding": "gzip, deflate", "Host": "www.sec.gov"}
    try:
        resp = requests.get(url, headers=headers, timeout=120)
        resp.raise_for_status()
    except Exception as exc:
        log.warning("%sQ%s download failed: %s", year, quarter, exc)
        return "failed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    (raw_dir / f"{year}q{quarter}.zip").write_bytes(resp.content)
    try:
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            for name in ("sub", "num", "tag"):
                with zf.open(f"{name}.txt") as fh:
                    df = pd.read_csv(fh, sep="\t", low_memory=False)
                bronze_dir.mkdir(parents=True, exist_ok=True)
                df.to_parquet(out[name], index=False)
                log.info("%sQ%s %s: %s rows", year, quarter, name, len(df))
    except Exception as exc:
        log.warning("%sQ%s convert failed: %s", year, quarter, exc)
        return "failed"
    return "ok"


def main():
    ap = argparse.ArgumentParser(description="Download SEC FSDS quarters")
    ap.add_argument("--quarters", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    settings = load_settings()
    results = {}
    for year, quarter in quarter_list(args.quarters):
        results[f"{year}Q{quarter}"] = download_quarter(year, quarter, settings, args.force)
    print(results)


if __name__ == "__main__":
    main()
