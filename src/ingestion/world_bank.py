"""World Bank macro context (GDP, inflation) for the sample countries.

Tries the World Bank API; if offline, falls back to the small static
file in data/sample/world_bank_sample.csv so the pipeline still runs.
Run: python -m src.ingestion.world_bank
"""
import logging
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, load_settings, logger  # noqa: E402

log = logging.getLogger("fip.world_bank")


def fetch_indicator(country, indicator):
    url = (f"https://api.worldbank.org/v2/country/{country}/indicator/"
           f"{indicator}?format=json&per_page=100&date=2020:2024")
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()[1] or []
    return [{"country": country, "indicator": indicator, "year": int(d["date"]),
             "value": d["value"]} for d in data if d["value"] is not None]


def main():
    settings = load_settings()
    rows = []
    try:
        for country in settings["world_bank"]["countries"]:
            for indicator in settings["world_bank"]["indicators"]:
                rows.extend(fetch_indicator(country, indicator))
        source = "api"
    except Exception as exc:
        log.warning("World Bank API failed (%s); using static sample file", exc)
        sample = DATA_DIR / "sample" / "world_bank_sample.csv"
        if sample.exists():
            df = pd.read_csv(sample)
            out = DATA_DIR / "processed" / "world_bank.csv"
            out.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(out, index=False)
            print(f"world bank: {len(df)} rows from static sample -> {out}")
            return
        raise
    df = pd.DataFrame(rows)
    out = DATA_DIR / "processed" / "world_bank.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"world bank: {len(df)} rows from {source} -> {out}")


if __name__ == "__main__":
    main()
