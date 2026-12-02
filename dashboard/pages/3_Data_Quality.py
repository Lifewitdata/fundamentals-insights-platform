"""Data Quality view: quality score, flagged anomalies, missing data."""
import sys
from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR  # noqa: E402

st.header("Data Quality view")
con = duckdb.connect(str(DATA_DIR / "warehouse.duckdb"), read_only=True)
quality = con.execute("SELECT * FROM dq_quality").fetchdf()
issues = con.execute("SELECT * FROM dq_issues").fetchdf()
nulls = con.execute("SELECT * FROM dq_null_rates").fetchdf()
con.close()

st.metric("Average quality score", f"{quality['quality_score'].mean():.1f}")
st.subheader("Lowest quality scores")
st.dataframe(quality.nsmallest(10, "quality_score"))
st.subheader("Issues by check")
st.dataframe(issues["check_name"].value_counts().reset_index()
             .rename(columns={"index": "check", "count": "n"}))
st.subheader("Flagged issues")
st.dataframe(issues)
st.subheader("Null rate by metric and year")
fig = px.bar(nulls, x="fiscal_year", y="rows_null", color="standard_metric",
             title="Null rows per metric per year")
st.plotly_chart(fig, use_container_width=True)
