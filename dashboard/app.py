"""Streamlit dashboard — reads gold tables only, never recalculates
business logic. Run: streamlit run dashboard/app.py
Pages live in dashboard/pages/: Executive, Analyst, Data Quality.
"""
import sys
from pathlib import Path

import duckdb
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

st.set_page_config(page_title="Fundamentals Insights Platform", layout="wide")
st.title("Global Company Fundamentals — Insights Platform")
st.write("Revenue, profit, debt, and equity for 85 companies across "
         "4 countries and 6 sectors, 2020–2024. Sample data is synthetic; "
         "see the README before quoting any number.")
st.write("Use the pages on the left: **Executive**, **Analyst**, "
         "**Data Quality**. All three read the gold marts only.")
