"""Executive view: KPI cards, sector/country comparison, top movers."""
import sys
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR  # noqa: E402

st.header("Executive view")
con = duckdb.connect(str(DATA_DIR / "warehouse.duckdb"), read_only=True)
mart = con.execute("SELECT * FROM mart_company_year").fetchdf()
sector = con.execute("SELECT * FROM mart_sector_year").fetchdf()
con.close()

year = st.selectbox("Year", sorted(mart["fiscal_year"].unique(), reverse=True))
d = mart[mart["fiscal_year"] == year]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Companies", len(d))
c2.metric("Median net margin", f"{d['net_margin'].median() * 100:.1f}%")
c3.metric("Median debt / equity", f"{d['debt_to_equity'].median():.2f}")
c4.metric("Flagged companies", int(d["flag_suspicious"].sum()))
st.subheader("Average net margin by sector")
fig = px.bar(sector[sector["fiscal_year"] == year], x="sector",
             y="avg_net_margin", title=f"Avg net margin by sector, {year}")
st.plotly_chart(fig, use_container_width=True)
st.subheader("Average revenue growth by sector")
fig2 = px.bar(sector[sector["fiscal_year"] == year], x="sector",
              y="avg_revenue_yoy", title=f"Avg revenue YoY by sector, {year}")
st.plotly_chart(fig2, use_container_width=True)
st.subheader("Top movers — revenue YoY")
st.dataframe(d.nlargest(10, "revenue_yoy")[["ticker", "sector", "country", "revenue_yoy", "net_margin"]])
st.subheader("Laggards — revenue YoY")
st.dataframe(d.nsmallest(10, "revenue_yoy")[["ticker", "sector", "country", "revenue_yoy", "net_margin"]])
