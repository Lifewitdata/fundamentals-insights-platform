"""SEC companyfacts API — fill gaps for one company at a time.

https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json
Returns every fact the company has filed, in long form. Use sparingly:
one request per company, with the same User-Agent as the bulk download.
Run: python -m src.ingestion.companyfacts --cik 320193 --out data/bronze/companyfacts_AAPL.parquet
"""
import argparse
import json
import logging
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, load_settings, logger  # noqa: E402

log = logging.getLogger("fip.companyfacts")


def fetch_companyfacts(cik, settings):
    cik = str(cik).zfill(10)
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    headers = {"User-Agent": settings["sec"]["user_agent"], "Host": "data.sec.gov"}
    resp = requests.get(url, headers=headers, timeout=60)
    resp.raise_for_status()
    return resp.json()


def to_long(payload):
    rows = []
    for taxonomy, facts in payload.get("facts", {}).items():
        for tag, info in facts.items():
            for unit, entries in info.get("units", {}).items():
                for e in entries:
                    rows.append({"tag": tag, "taxonomy": taxonomy, "uom": unit,
                                 "value": e.get("val"), "end": e.get("end"),
                                 "filed": e.get("filed"), "form": e.get("form"),
                                 "frame": e.get("frame")})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cik", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    settings = load_settings()
    payload = fetch_companyfacts(args.cik, settings)
    df = to_long(payload)
    out = Path(args.out) if args.out else DATA_DIR / "bronze" / f"companyfacts_{args.cik}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    print(f"companyfacts {args.cik}: {len(df):,} facts -> {out}")


if __name__ == "__main__":
    main()
