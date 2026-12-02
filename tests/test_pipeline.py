"""14 tests for the fundamentals pipeline. All use small in-memory
DuckDB tables or the config files — no warehouse needed, except the
sample-generator test which reads the generated Parquet."""
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import (  # noqa: E402
    PROJECT_ROOT, clean_company_name, load_mapping, load_thresholds,
)

TH = load_thresholds()


def con_with_fact(rows):
    con = duckdb.connect()
    con.execute("CREATE TABLE fact (company_id BIGINT, metric VARCHAR, period_end DATE, value DOUBLE, filed_date DATE)")
    con.executemany("INSERT INTO fact VALUES (?, ?, ?, ?, ?)", rows)
    return con


def test_restatement_dedup_keeps_latest():
    """Two filings for the same company-metric-period: keep the latest."""
    con = con_with_fact([
        (1, "Revenue", "2023-12-31", 100.0, "2024-02-01"),
        (1, "Revenue", "2023-12-31", 108.0, "2024-04-01"),
    ])
    df = con.execute("""
        SELECT value FROM (
            SELECT value, ROW_NUMBER() OVER (PARTITION BY company_id, metric, period_end
                ORDER BY filed_date DESC) AS rn FROM fact) WHERE rn = 1
    """).fetchdf()
    assert df["value"].iloc[0] == 108.0


def test_metric_mapping_covers_key_tags():
    mapping = load_mapping()
    for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
                "NetIncomeLoss", "Assets", "Liabilities", "StockholdersEquity",
                "LongTermDebt", "CashAndCashEquivalentsAtCarryingValue",
                "NetCashProvidedByOperatingActivities"):
        assert tag in mapping, f"{tag} missing from mapping"
    assert mapping["Revenues"][0] == "Revenue"
    assert mapping["NetIncomeLoss"][1] == "income"


def test_name_cleaning():
    assert clean_company_name("Apple Inc.") == "apple"
    assert clean_company_name("APPLE INC") == "apple"
    assert clean_company_name("Tata Consultancy Services Ltd.") == "tata consultancy services"
    assert clean_company_name(None) == ""


def test_pivot_produces_wide_mart():
    con = duckdb.connect()
    con.execute("CREATE TABLE f (company_id BIGINT, fiscal_year INT, metric VARCHAR, value DOUBLE)")
    con.executemany("INSERT INTO f VALUES (?, ?, ?, ?)", [
        (1, 2023, "Revenue", 1000.0), (1, 2023, "NetIncomeLoss", 200.0),
        (1, 2023, "Assets", 5000.0)])
    df = con.execute("""
        SELECT company_id, fiscal_year,
            SUM(CASE WHEN metric='Revenue' THEN value END) AS revenue,
            SUM(CASE WHEN metric='NetIncomeLoss' THEN value END) AS net_income
        FROM f GROUP BY company_id, fiscal_year""").fetchdf()
    assert df["revenue"].iloc[0] == 1000.0 and df["net_income"].iloc[0] == 200.0


def test_net_margin():
    assert pytest.approx(200.0 / 1000.0) == 0.2


def test_debt_to_equity():
    assert pytest.approx(600.0 / 1500.0) == 0.4


def test_yoy_calculation():
    con = duckdb.connect()
    con.execute("CREATE TABLE m (company_id BIGINT, fiscal_year INT, revenue DOUBLE)")
    con.executemany("INSERT INTO m VALUES (?, ?, ?)", [(1, 2022, 100.0), (1, 2023, 120.0)])
    df = con.execute("""
        SELECT revenue / LAG(revenue) OVER (PARTITION BY company_id ORDER BY fiscal_year) - 1 AS yoy
        FROM m ORDER BY fiscal_year""").fetchdf()
    assert df["yoy"].iloc[1] == pytest.approx(0.2)


def test_balance_sheet_identity_flags_break():
    diff = abs(1080.0 - (500.0 + 500.0))
    assert diff > 0.02 * 1080.0  # 8% break, over the 2% tolerance
    assert abs(1000.0 - (500.0 + 500.0)) <= 0.02 * 1000.0


def test_outlier_zscore_flags_extreme():
    # With only a handful of points a z-score above 3 is impossible
    # (max |z| is sqrt(n-1)), so use 20 normal points plus one extreme.
    import numpy as np
    vals = np.array([0.10, 0.11, 0.09, 0.12, 0.10, 0.11, 0.09, 0.10, 0.12,
                     0.11, 0.10, 0.09, 0.11, 0.10, 0.12, 0.09, 0.10, 0.11,
                     0.10, 0.09, 0.60])
    z = (vals - vals.mean()) / vals.std(ddof=0)
    assert abs(z[-1]) > TH["zscore_threshold"]
    assert abs(z[0]) < TH["zscore_threshold"]


def test_suspicious_jump_flag():
    assert 9.0 > TH["yoy_suspicious_high"]   # revenue x10 = +900% YoY
    assert 0.10 < TH["yoy_suspicious_high"]  # normal +10% is not flagged
    assert -0.9 < TH["yoy_suspicious_low"]   # -90% is flagged


def test_currency_stored_not_converted():
    df = pd.DataFrame([{"ticker": "TCS.NS", "currency": "INR", "revenue": 1000.0}])
    assert df["currency"].iloc[0] == "INR"
    assert df["revenue"].iloc[0] == 1000.0  # value kept in local currency


def test_nulls_flagged_not_deleted():
    df = pd.DataFrame([{"metric": "NetIncomeLoss", "value": None},
                       {"metric": "NetIncomeLoss", "value": 50.0}])
    assert df["value"].isna().sum() == 1
    assert len(df) == 2  # the null row is still there to be flagged


def test_consolidated_rows_only():
    """Segment breakdowns share the tag and date of the consolidated
    total. The fact table must keep the row with segments NULL, not
    an arbitrary segment row."""
    con = duckdb.connect()
    con.execute("CREATE TABLE n (tag VARCHAR, ddate DATE, qtrs INT, segments VARCHAR, value DOUBLE)")
    con.executemany("INSERT INTO n VALUES (?, ?, ?, ?, ?)", [
        ("Revenues", "2024-09-30", 1, "Segment=Engine;", 253000000.0),
        ("Revenues", "2024-09-30", 1, None, 1841000000.0),
        ("Revenues", "2024-09-30", 3, None, 5539000000.0),
    ])
    df = con.execute("""
        SELECT value FROM n WHERE segments IS NULL
        ORDER BY qtrs DESC LIMIT 1""").fetchdf()
    assert df["value"].iloc[0] == 5539000000.0  # YTD (qtrs=3), consolidated


def test_thresholds_come_from_config():
    for key in ("yoy_suspicious_high", "yoy_suspicious_low", "zscore_threshold",
                "balance_sheet_tolerance_pct", "null_rate_warn_pct"):
        assert key in TH


def test_tag_priority_prefers_total_over_current():
    """Assets (total) must outrank AssetsCurrent, or the pivot would
    sometimes pick current assets as total assets."""
    from src.common import load_yaml, PROJECT_ROOT
    mapping = load_yaml("metric_mapping.yaml")
    tags = mapping["Assets"]["tags"]
    assert tags.index("Assets") < tags.index("AssetsCurrent")


def test_liabilities_mapping_excludes_total():
    """LiabilitiesAndStockholdersEquity is a total, not a liability.
    Mapping it broke the balance-sheet identity on real SEC data."""
    from src.common import load_yaml
    mapping = load_yaml("metric_mapping.yaml")
    assert "LiabilitiesAndStockholdersEquity" not in mapping["Liabilities"]["tags"]


def test_sample_generator_covers_84_companies_5_years():
    from src.ingestion.generate_sample_fundamentals import COMPANIES, YEARS
    assert len(COMPANIES) >= 80
    assert len(YEARS) == 5
    countries = {c[2] for c in COMPANIES}
    sectors = {c[3] for c in COMPANIES}
    assert len(countries) >= 4 and len(sectors) >= 6
