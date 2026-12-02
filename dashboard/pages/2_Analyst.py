"""Analyst view: company drill-down, filters, ratio trends."""
import sys
from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.common import DATA_DIR  # noqa: E402

st.header("Analyst view")
con = duckdb.connect(str(DATA_DIR / "warehouse.duckdb"), read_only=True)
mart = con.execute("SELECT * FROM mart_company_year").fetchdf()
con.close()

sector = st.multiselect("Sector", sorted(mart["sector"].unique()),
                        default=sorted(mart["sector"].unique()))
country = st.multiselect("Country", sorted(mart["country"].unique()),
                         default=sorted(mart["country"].unique()))
d = mart[mart["sector"].isin(sector) & mart["country"].isin(country)]
ticker = st.selectbox("Company", sorted(d["ticker"].unique()))
one = d[d["ticker"] == ticker].sort_values("fiscal_year")
st.subheader(f"{ticker} — {one.iloc[0]['sector']}, {one.iloc[0]['country']}")
st.dataframe(one[["fiscal_year", "revenue", "net_income", "net_margin",
                  "debt_to_equity", "revenue_yoy", "flag_suspicious"]])
fig = px.line(one, x="fiscal_year", y=["revenue", "net_income"],
              title=f"{ticker}: revenue and net income")
st.plotly_chart(fig, use_container_width=True)
fig2 = px.line(one, x="fiscal_year", y=["net_margin", "debt_to_equity"],
               title=f"{ticker}: net margin and debt / equity")
st.plotly_chart(fig2, use_container_width=True)
