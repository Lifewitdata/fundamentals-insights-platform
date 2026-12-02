"""yfinance fundamentals — the non-US global add-on.

Pulls annual financials / balance sheet for a small list of tickers
(default: the non-US tickers in config/settings.yaml) and writes them
in the same long format as the SEC facts, so the cleaning layer can
treat them the same way. Fails gracefully per ticker (logged, skipped).
Run: python -m src.ingestion.yfinance_fundamentals
"""
import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, load_settings, logger  # noqa: E402

log = logging.getLogger("fip.yfinance")

TAG_MAP = {
    "Total Revenue": "Revenue", "Revenue": "Revenue",
    "Net Income": "NetIncomeLoss",
    "Total Assets": "Assets", "Total Liabilities Net Minority Interest": "Liabilities",
    "Total Equity Gross Minority Interest": "StockholdersEquity",
    "Long Term Debt": "LongTermDebt",
    "Cash And Cash Equivalents": "CashAndCashEquivalents",
    "Operating Cash Flow": "OperatingCashFlow",
}


def fetch_ticker(ticker):
    import yfinance as yf

    t = yf.Ticker(ticker)
    frames = []
    for label, df in (("income", t.financials), ("balance", t.balance_sheet),
                      ("cashflow", t.cashflow)):
        if df is None or df.empty:
            continue
        df = df.copy()
        df["statement"] = label
        frames.append(df)
    if not frames:
        return pd.DataFrame()
    combined = pd.concat(frames)
    rows = []
    for idx, row in combined.iterrows():
        metric = TAG_MAP.get(str(idx).strip())
        if not metric:
            continue
        for col, value in row.items():
            if str(col) in ("statement",):
                continue
            try:
                year = pd.Timestamp(col).year
            except Exception:
                continue
            if pd.isna(value):
                continue
            rows.append({"ticker": ticker, "fiscal_year": year,
                         "standard_metric": metric, "value": float(value),
                         "source": "yfinance"})
    return pd.DataFrame(rows)


def main():
    settings = load_settings()
    tickers = settings["yfinance"]["tickers"]
    out_dir = DATA_DIR / "bronze" / "yfinance"
    out_dir.mkdir(parents=True, exist_ok=True)
    all_rows, ok, failed = [], 0, 0
    for ticker in tickers:
        try:
            df = fetch_ticker(ticker)
            if df.empty:
                raise ValueError("no fundamentals returned")
            df.to_parquet(out_dir / f"{ticker.replace('.', '_')}.parquet", index=False)
            all_rows.append(df)
            ok += 1
            log.info("%s: %s rows", ticker, len(df))
        except Exception as exc:
            failed += 1
            log.warning("%s failed: %s", ticker, exc)
    if all_rows:
        pd.concat(all_rows).to_parquet(out_dir / "yfinance_fundamentals.parquet", index=False)
    print(f"yfinance fundamentals: {ok} ok, {failed} failed")


if __name__ == "__main__":
    main()
