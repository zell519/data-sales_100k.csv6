import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Allow running as: streamlit run day06/dashboard.py
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "sales_100k.csv"

st.set_page_config(
    page_title="Day 6 - 100K Sales Dashboard",
    layout="wide",
)

@st.cache_data
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        return pd.DataFrame()
    sales = pd.read_csv(DATA_PATH, parse_dates=["date"])
    return sales


sales = load_data()

st.title("100,000 Sales Analysis")

if sales.empty:
    st.error(
        "Dataset not found. Generate it with: "
        "`python day06/generate_sales.py --output data/sales_100k.csv`"
    )
    st.stop()

st.sidebar.header("Filters")
regions = ["All"] + sorted(sales["region"].unique().tolist())
categories = ["All"] + sorted(sales["category"].unique().tolist())
selected_region = st.sidebar.selectbox("Region", regions)
selected_category = st.sidebar.selectbox("Category", categories)

minimum = sales["date"].min().date()
maximum = sales["date"].max().date()
date_range = st.sidebar.date_input(
    "Date range",
    value=(minimum, maximum),
    min_value=minimum,
    max_value=maximum,
)

filtered = sales.copy()
if selected_region != "All":
    filtered = filtered[filtered["region"] == selected_region]
if selected_category != "All":
    filtered = filtered[filtered["category"] == selected_category]

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        (filtered["date"].dt.date >= start_date)
        & (filtered["date"].dt.date <= end_date)
    ]

st.caption(
    f"Showing {len(filtered):,} sale lines. "
    f"A sale line is a CSV row; an order can contain multiple sale lines."
)

if filtered.empty:
    st.warning("No sales match the selected filters.")
    st.stop()

total_revenue = filtered["sales"].sum()
unique_orders = filtered["order_id"].nunique()
unique_customers = filtered["customer_id"].nunique()
average_order_value = (
    filtered.groupby("order_id", sort=False)["sales"].sum().mean()
)

metric_columns = st.columns(4)
metric_columns[0].metric("Revenue", f"${total_revenue:,.2f}")
metric_columns[1].metric("Sale lines", f"{len(filtered):,}")
metric_columns[2].metric("Unique orders", f"{unique_orders:,}")
metric_columns[3].metric("Average order value", f"${average_order_value:,.2f}")

monthly = (
    filtered.assign(month=filtered["date"].dt.to_period("M").astype(str))
    .groupby("month", sort=True)["sales"]
    .sum()
)
st.subheader("Monthly Revenue")
st.line_chart(monthly)

region_revenue = (
    filtered.groupby("region", sort=False)["sales"].sum().sort_values(ascending=False)
)
category_revenue = (
    filtered.groupby("category", sort=False)["sales"].sum().sort_values(ascending=False)
)

chart_columns = st.columns(2)
chart_columns[0].subheader("Revenue by Region")
chart_columns[0].bar_chart(region_revenue)
chart_columns[1].subheader("Revenue by Category")
chart_columns[1].bar_chart(category_revenue)
