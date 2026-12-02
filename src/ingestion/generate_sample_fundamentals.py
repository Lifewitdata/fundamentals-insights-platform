"""Generate realistic synthetic fundamentals for offline testing.

84 companies, 5 fiscal years (2020-2024), 6 sectors, 4 countries.
Fixed seed 42 so every run is the same. Values are synthetic and
realistic, NOT real company filings — say so in any interview.

What is built in on purpose (so the pipeline has something to find):
- 8 restated company-years: filed twice, later filing differs.
- 10 messy company names (case, punctuation, suffixes).
- ~4% nulls in Net Income / Cash / Operating Cash Flow.
- 5 real-looking jumps: revenue roughly triples and stays up.
- 5 bad-data jumps: revenue x10 for one year, then back to normal.
- 3 negative-equity cases and 6 balance-sheet breaks.
Run: python src/ingestion/generate_sample_fundamentals.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR, PROJECT_ROOT  # noqa: E402

SEED = 42
YEARS = [2020, 2021, 2022, 2023, 2024]

# ticker, name, country, sector, currency, exchange, revenue base (local m)
COMPANIES = [
    ("AAPL", "Apple Inc.", "United States", "Technology", "USD", "NASDAQ", 270000),
    ("MSFT", "Microsoft Corporation", "United States", "Technology", "USD", "NASDAQ", 150000),
    ("NVDA", "NVIDIA Corporation", "United States", "Technology", "USD", "NASDAQ", 25000),
    ("ADBE", "Adobe Inc.", "United States", "Technology", "USD", "NASDAQ", 13000),
    ("CRM", "Salesforce, Inc.", "United States", "Technology", "USD", "NYSE", 21000),
    ("ORCL", "Oracle Corporation", "United States", "Technology", "USD", "NYSE", 39000),
    ("IBM", "International Business Machines Corp.", "United States", "Technology", "USD", "NYSE", 73000),
    ("INTC", "Intel Corporation", "United States", "Technology", "USD", "NASDAQ", 77000),
    ("QCOM", "QUALCOMM Incorporated", "United States", "Technology", "USD", "NASDAQ", 24000),
    ("TXN", "Texas Instruments Inc.", "United States", "Technology", "USD", "NASDAQ", 15000),
    ("AMZN", "Amazon.com, Inc.", "United States", "Consumer Discretionary", "USD", "NASDAQ", 380000),
    ("TSLA", "Tesla, Inc.", "United States", "Consumer Discretionary", "USD", "NASDAQ", 50000),
    ("HD", "Home Depot, Inc.", "United States", "Consumer Discretionary", "USD", "NYSE", 130000),
    ("NKE", "NIKE, Inc.", "United States", "Consumer Discretionary", "USD", "NYSE", 40000),
    ("MCD", "McDonald's Corporation", "United States", "Consumer Discretionary", "USD", "NYSE", 21000),
    ("SBUX", "Starbucks Corporation", "United States", "Consumer Discretionary", "USD", "NASDAQ", 26000),
    ("JPM", "JPMorgan Chase & Co.", "United States", "Financials", "USD", "NYSE", 120000),
    ("BAC", "Bank of America Corp.", "United States", "Financials", "USD", "NYSE", 90000),
    ("WFC", "Wells Fargo & Company", "United States", "Financials", "USD", "NYSE", 78000),
    ("GS", "The Goldman Sachs Group, Inc.", "United States", "Financials", "USD", "NYSE", 47000),
    ("V", "Visa Inc.", "United States", "Financials", "USD", "NYSE", 23000),
    ("MA", "Mastercard Incorporated", "United States", "Financials", "USD", "NYSE", 18000),
    ("JNJ", "Johnson & Johnson", "United States", "Healthcare", "USD", "NYSE", 82000),
    ("PFE", "Pfizer Inc.", "United States", "Healthcare", "USD", "NYSE", 41000),
    ("MRK", "Merck & Co., Inc.", "United States", "Healthcare", "USD", "NYSE", 48000),
    ("UNH", "UnitedHealth Group Inc.", "United States", "Healthcare", "USD", "NYSE", 250000),
    ("LLY", "Eli Lilly and Company", "United States", "Healthcare", "USD", "NYSE", 24000),
    ("ABBV", "AbbVie Inc.", "United States", "Healthcare", "USD", "NYSE", 45000),
    ("XOM", "Exxon Mobil Corporation", "United States", "Energy", "USD", "NYSE", 180000),
    ("CVX", "Chevron Corporation", "United States", "Energy", "USD", "NYSE", 120000),
    ("COP", "ConocoPhillips", "United States", "Energy", "USD", "NYSE", 30000),
    ("CAT", "Caterpillar Inc.", "United States", "Industrials", "USD", "NYSE", 41000),
    ("BA", "The Boeing Company", "United States", "Industrials", "USD", "NYSE", 58000),
    ("GE", "General Electric Company", "United States", "Industrials", "USD", "NYSE", 79000),
    ("HON", "Honeywell International Inc.", "United States", "Industrials", "USD", "NASDAQ", 34000),
    ("UPS", "United Parcel Service, Inc.", "United States", "Industrials", "USD", "NYSE", 84000),
    ("FDX", "FedEx Corporation", "United States", "Industrials", "USD", "NYSE", 69000),
    ("GOOGL", "Alphabet Inc.", "United States", "Communication Services", "USD", "NASDAQ", 180000),
    ("META", "Meta Platforms, Inc.", "United States", "Communication Services", "USD", "NASDAQ", 85000),
    ("NFLX", "Netflix, Inc.", "United States", "Communication Services", "USD", "NASDAQ", 25000),
    ("DIS", "The Walt Disney Company", "United States", "Communication Services", "USD", "NYSE", 65000),
    ("RELIANCE.NS", "Reliance Industries Ltd.", "India", "Energy", "INR", "NSE", 450000),
    ("TCS.NS", "Tata Consultancy Services Ltd.", "India", "Technology", "INR", "NSE", 160000),
    ("INFY.NS", "Infosys Ltd.", "India", "Technology", "INR", "NSE", 120000),
    ("HDFCBANK.NS", "HDFC Bank Ltd.", "India", "Financials", "INR", "NSE", 150000),
    ("ICICIBANK.NS", "ICICI Bank Ltd.", "India", "Financials", "INR", "NSE", 120000),
    ("HINDUNILVR.NS", "Hindustan Unilever Ltd.", "India", "Consumer Discretionary", "INR", "NSE", 45000),
    ("MARUTI.NS", "Maruti Suzuki India Ltd.", "India", "Consumer Discretionary", "INR", "NSE", 90000),
    ("TATAMOTORS.NS", "Tata Motors Ltd.", "India", "Consumer Discretionary", "INR", "NSE", 250000),
    ("SUNPHARMA.NS", "Sun Pharmaceutical Industries Ltd.", "India", "Healthcare", "INR", "NSE", 35000),
    ("LT.NS", "Larsen & Toubro Ltd.", "India", "Industrials", "INR", "NSE", 140000),
    ("ITC.NS", "ITC Ltd.", "India", "Consumer Discretionary", "INR", "NSE", 55000),
    ("WIPRO.NS", "Wipro Ltd.", "India", "Technology", "INR", "NSE", 80000),
    ("HCLTECH.NS", "HCL Technologies Ltd.", "India", "Technology", "INR", "NSE", 90000),
    ("SBIN.NS", "State Bank of India", "India", "Financials", "INR", "NSE", 300000),
    ("ONGC.NS", "Oil and Natural Gas Corporation Ltd.", "India", "Energy", "INR", "NSE", 400000),
    ("TATASTEEL.NS", "Tata Steel Ltd.", "India", "Industrials", "INR", "NSE", 200000),
    ("BAJFINANCE.NS", "Bajaj Finance Ltd.", "India", "Financials", "INR", "NSE", 30000),
    ("ASIANPAINT.NS", "Asian Paints Ltd.", "India", "Consumer Discretionary", "INR", "NSE", 25000),
    ("7203.T", "Toyota Motor Corporation", "Japan", "Consumer Discretionary", "JPY", "TSE", 2800000),
    ("6758.T", "Sony Group Corporation", "Japan", "Technology", "JPY", "TSE", 850000),
    ("9984.T", "SoftBank Group Corp.", "Japan", "Communication Services", "JPY", "TSE", 550000),
    ("6861.T", "Keyence Corporation", "Japan", "Technology", "JPY", "TSE", 500000),
    ("8306.T", "Mitsubishi UFJ Financial Group, Inc.", "Japan", "Financials", "JPY", "TSE", 450000),
    ("4502.T", "Takeda Pharmaceutical Company Ltd.", "Japan", "Healthcare", "JPY", "TSE", 380000),
    ("7267.T", "Honda Motor Co., Ltd.", "Japan", "Consumer Discretionary", "JPY", "TSE", 1300000),
    ("7751.T", "Canon Inc.", "Japan", "Technology", "JPY", "TSE", 340000),
    ("7974.T", "Nintendo Co., Ltd.", "Japan", "Communication Services", "JPY", "TSE", 160000),
    ("9432.T", "Nippon Telegraph and Telephone Corp.", "Japan", "Communication Services", "JPY", "TSE", 1200000),
    ("6501.T", "Hitachi, Ltd.", "Japan", "Industrials", "JPY", "TSE", 850000),
    ("8058.T", "Mitsubishi Corporation", "Japan", "Industrials", "JPY", "TSE", 1400000),
    ("6902.T", "Denso Corporation", "Japan", "Consumer Discretionary", "JPY", "TSE", 500000),
    ("4063.T", "Shin-Etsu Chemical Co., Ltd.", "Japan", "Industrials", "JPY", "TSE", 200000),
    ("HSBA.L", "HSBC Holdings plc", "United Kingdom", "Financials", "GBP", "LSE", 50000),
    ("AZN.L", "AstraZeneca PLC", "United Kingdom", "Healthcare", "GBP", "LSE", 33000),
    ("SHEL.L", "Shell plc", "United Kingdom", "Energy", "GBP", "LSE", 250000),
    ("BP.L", "BP p.l.c.", "United Kingdom", "Energy", "GBP", "LSE", 180000),
    ("ULVR.L", "Unilever PLC", "United Kingdom", "Consumer Discretionary", "GBP", "LSE", 52000),
    ("RIO.L", "Rio Tinto plc", "United Kingdom", "Industrials", "GBP", "LSE", 44000),
    ("GSK.L", "GSK plc", "United Kingdom", "Healthcare", "GBP", "LSE", 30000),
    ("LLOY.L", "Lloyds Banking Group plc", "United Kingdom", "Financials", "GBP", "LSE", 17000),
    ("BATS.L", "British American Tobacco p.l.c.", "United Kingdom", "Consumer Discretionary", "GBP", "LSE", 26000),
    ("VOD.L", "Vodafone Group Plc", "United Kingdom", "Communication Services", "GBP", "LSE", 44000),
    ("NG.L", "National Grid plc", "United Kingdom", "Industrials", "GBP", "LSE", 19000),
    ("DGE.L", "Diageo plc", "United Kingdom", "Consumer Discretionary", "GBP", "LSE", 15000),
]

# Sector behaviour: (base net margin, debt/equity, asset intensity)
SECTOR = {
    "Technology": (0.22, 0.4, 1.1),
    "Healthcare": (0.18, 0.5, 1.6),
    "Financials": (0.25, 1.8, 6.0),
    "Energy": (0.12, 0.8, 1.4),
    "Consumer Discretionary": (0.08, 1.0, 0.9),
    "Industrials": (0.10, 0.9, 1.2),
    "Communication Services": (0.16, 0.7, 1.5),
}
# Revenue growth by sector and year (2021..2024; 2020 is the base year).
GROWTH = {
    "Technology": {2021: 0.22, 2022: -0.04, 2023: 0.08, 2024: 0.14},
    "Healthcare": {2021: 0.07, 2022: 0.05, 2023: 0.06, 2024: 0.07},
    "Financials": {2021: 0.10, 2022: 0.10, 2023: 0.12, 2024: 0.06},
    "Energy": {2021: 0.35, 2022: 0.55, 2023: -0.12, 2024: 0.03},
    "Consumer Discretionary": {2021: 0.18, 2022: -0.02, 2023: 0.09, 2024: 0.07},
    "Industrials": {2021: 0.12, 2022: 0.04, 2023: 0.08, 2024: 0.06},
    "Communication Services": {2021: 0.20, 2022: -0.03, 2023: 0.07, 2024: 0.11},
}
# Margin shock: tech margins fell in 2022, energy margins rose in 2022.
MARGIN_SHOCK = {("Technology", 2022): -0.05, ("Energy", 2022): 0.10, ("Energy", 2021): 0.04}

# (ticker, year) -> forced revenue multiplier. Real-looking = stays up next year.
REAL_JUMPS = {("NVDA", 2023): 2.8, ("TCS.NS", 2022): 2.6, ("7203.T", 2021): 2.4,
              ("AZN.L", 2023): 2.9, ("RELIANCE.NS", 2022): 2.5}
# Bad-data jumps: one-year spike, back to normal the year after.
BAD_JUMPS = {("INTC", 2022): 10.0, ("MCD", 2021): 9.0, ("HDFCBANK.NS", 2023): 11.0,
             ("6758.T", 2022): 8.5, ("GSK.L", 2024): 9.5}
RESTATEMENTS = [("AAPL", 2022), ("MSFT", 2021), ("JPM", 2023), ("XOM", 2022),
                ("TCS.NS", 2023), ("7203.T", 2024), ("HSBA.L", 2022), ("AMZN", 2023)]
BS_BREAKS = [("BA", 2022), ("GE", 2023), ("TATAMOTORS.NS", 2021), ("7974.T", 2023),
             ("BATS.L", 2022), ("COP", 2024)]
NEGATIVE_EQUITY = [("BA", 2023), ("INTC", 2023), ("TATASTEEL.NS", 2022)]
MESSY_NAMES = {"AAPL": "  APPLE INC. ", "MSFT": "MICROSOFT CORP", "JPM": "JPMorgan Chase & Co.",
               "TCS.NS": "tata consultancy services ltd.", "7203.T": "TOYOTA MOTOR CORP.",
               "HSBA.L": "Hsbc Holdings Plc", "XOM": "Exxon Mobil Corp", "AMZN": "AMAZON.COM INC.",
               "RELIANCE.NS": "Reliance Industries Limited", "SHEL.L": "SHELL PLC"}

REVENUE_TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"]
NI_TAGS = ["NetIncomeLoss", "ProfitLoss"]


def period_end(country, year):
    # India files March year-ends; the rest use December year-ends.
    if country == "India":
        return pd.Timestamp(year=year, month=3, day=31).date()
    return pd.Timestamp(year=year, month=12, day=31).date()


def generate(seed=SEED):
    rng = np.random.default_rng(seed)
    sub_rows, num_rows, tag_rows = [], [], []
    seen_tags = set()
    for i, (ticker, name, country, sector, currency, exchange, base) in enumerate(COMPANIES):
        cik = 100000 + i
        margin0, de0, asset_int = SECTOR[sector]
        revenue = float(base)
        # Debt varies by company, not just by sector: otherwise the
        # debt-to-equity distribution would be one flat number per sector.
        de = de0 * float(rng.uniform(0.7, 1.3))
        for year in YEARS:
            if year > 2020:
                g = GROWTH[sector][year] + float(rng.normal(0, 0.08))
                revenue = revenue * (1 + g)
                # A bad-data jump is a one-year spike: undo it the next
                # year so revenue returns to trend (YoY about -90%).
                if (ticker, year - 1) in BAD_JUMPS:
                    revenue = revenue / BAD_JUMPS[(ticker, year - 1)]
            if (ticker, year) in REAL_JUMPS:
                revenue = revenue * REAL_JUMPS[(ticker, year)]
                # stays up: the next year grows from the new level
            if (ticker, year) in BAD_JUMPS:
                revenue = revenue * BAD_JUMPS[(ticker, year)]
            margin = margin0 + MARGIN_SHOCK.get((sector, year), 0.0) + float(rng.normal(0, 0.02))
            margin = max(-0.15, min(0.45, margin))
            net_income = revenue * margin
            assets = revenue * asset_int * float(rng.uniform(0.9, 1.1))
            equity = assets / (1 + de)
            liabilities = assets - equity
            if (ticker, year) in NEGATIVE_EQUITY:
                equity = -abs(equity) * 0.3
                liabilities = assets - equity
            if (ticker, year) in BS_BREAKS:
                assets = assets * 1.08  # breaks Assets = Liabilities + Equity
            debt = liabilities * float(rng.uniform(0.5, 0.7))
            cash = revenue * float(rng.uniform(0.10, 0.20))
            ocf = net_income * float(rng.uniform(1.05, 1.35))
            values = {
                "Revenue": revenue, "NetIncomeLoss": net_income, "Assets": assets,
                "Liabilities": liabilities, "StockholdersEquity": equity,
                "LongTermDebt": debt, "CashAndCashEquivalents": cash,
                "OperatingCashFlow": ocf,
            }
            # ~4% nulls in income/cash metrics for smaller companies
            for metric in ("NetIncomeLoss", "CashAndCashEquivalents", "OperatingCashFlow"):
                if base < 40000 and rng.random() < 0.04:
                    values[metric] = None
            end = period_end(country, year)
            filings = [(f"{ticker}-{year}-F1", pd.Timestamp(year=year, month=12, day=31).date() + pd.Timedelta(days=60))]
            if (ticker, year) in RESTATEMENTS:
                filings.append((f"{ticker}-{year}-F2", pd.Timestamp(year=year, month=12, day=31).date() + pd.Timedelta(days=150)))
            for fi, (filing_id, filed_date) in enumerate(filings):
                scale = 1.0
                if fi == 1:  # restated filing: revenue 8% higher, net income follows
                    scale = 1.08
                raw_name = MESSY_NAMES.get(ticker, name) if fi == 0 else name
                sub_rows.append({"adsh": filing_id, "cik": cik, "ticker": ticker,
                                 "name": raw_name, "country": country, "sector": sector,
                                 "industry": sector, "currency": currency,
                                 "exchange": exchange, "filed_date": filed_date,
                                 "period_end": end, "fiscal_year": year, "fiscal_period": "FY"})
                for metric, value in values.items():
                    if value is None:
                        continue
                    tag = metric
                    if metric == "Revenue":
                        tag = REVENUE_TAGS[i % 2]
                    if metric == "NetIncomeLoss":
                        tag = NI_TAGS[i % 2]
                    seen_tags.add(tag)
                    num_rows.append({"adsh": filing_id, "tag": tag, "version": "us-gaap/2023",
                                     "ddate": end, "qtrs": 4, "uom": currency,
                                     "value": round(float(value) * scale, 2) if metric != "NetIncomeLoss" else round(float(value) * scale, 2),
                                     "footnote": "", "standard_metric": metric})
    tag_rows = [{"tag": t, "version": "us-gaap/2023", "custom": 0, "abstract": 0,
                 "datatype": "monetary"} for t in sorted(seen_tags)]
    sub = pd.DataFrame(sub_rows)
    num = pd.DataFrame(num_rows)
    tag = pd.DataFrame(tag_rows)
    return sub, num, tag


def main():
    out = DATA_DIR / "sample"
    out.mkdir(parents=True, exist_ok=True)
    sub, num, tag = generate()
    sub.to_parquet(out / "sub_sample.parquet", index=False)
    num.to_parquet(out / "num_sample.parquet", index=False)
    tag.to_parquet(out / "tag_sample.parquet", index=False)
    companies = pd.DataFrame(
        [{"ticker": c[0], "name": c[1], "country": c[2], "sector": c[3],
          "currency": c[4], "exchange": c[5]} for c in COMPANIES])
    companies.to_csv(out / "companies_sample.csv", index=False)
    print(f"companies: {sub['ticker'].nunique()}")
    print(f"company-years: {sub['adsh'].nunique()} filings, {len(sub)} sub rows")
    print(f"num rows: {len(num):,}")
    print(f"date range: {num['ddate'].min()} to {num['ddate'].max()}")
    print(f"saved: {out}")


if __name__ == "__main__":
    main()
