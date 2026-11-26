from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from scripts.build_db import DB_FILE, load_database

st.set_page_config(page_title="Store Sales & Margin Check", layout="wide")


@st.cache_data
def get_order_details(db_path: Path) -> pd.DataFrame:
    sql = """
    SELECT
        o.order_id,
        o.order_date,
        o.quantity,
        o.discount,
        o.sales,
        o.profit,
        p.category,
        p.sub_category,
        p.product_name,
        c.segment,
        c.region,
        c.state
    FROM orders_fact o
    LEFT JOIN products p ON o.product_id = p.product_id
    LEFT JOIN customers c ON o.customer_id = c.customer_id
    """
    conn = sqlite3.connect(db_path)
    try:
        frame = pd.read_sql_query(sql, conn)
    finally:
        conn.close()
    frame["order_date"] = pd.to_datetime(frame["order_date"])
    return frame


if not DB_FILE.exists():
    load_database()

data = get_order_details(DB_FILE)

st.title("Store Sales & Discount Margin Review")
st.write("Interactive look at how discounting affects sales volume and net profit across categories.")

selected_region = st.sidebar.selectbox("Region", ["All"] + sorted(data["region"].dropna().unique().tolist()))
selected_segment = st.sidebar.selectbox("Customer Segment", ["All"] + sorted(data["segment"].dropna().unique().tolist()))

view = data.copy()
if selected_region != "All":
    view = view[view["region"] == selected_region]
if selected_segment != "All":
    view = view[view["segment"] == selected_segment]

sales_sum = view["sales"].sum()
profit_sum = view["profit"].sum()
margin_rate = (profit_sum / sales_sum * 100) if sales_sum else 0.0
avg_disc = view["discount"].mean() * 100 if len(view) else 0.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f"${sales_sum:,.0f}")
col2.metric("Total Profit", f"${profit_sum:,.0f}")
col3.metric("Profit Margin", f"{margin_rate:.1f}%")
col4.metric("Avg Discount", f"{avg_disc:.1f}%")

sub_perf = (
    view.groupby(["category", "sub_category"], as_index=False)
    .agg(sales=("sales", "sum"), profit=("profit", "sum"), avg_discount=("discount", "mean"))
    .sort_values("profit")
)
sub_perf["margin_pct"] = (sub_perf["profit"] / sub_perf["sales"]) * 100
sub_perf["avg_discount_pct"] = sub_perf["avg_discount"] * 100

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    fig_bar = px.bar(
        sub_perf.head(10),
        x="profit",
        y="sub_category",
        orientation="h",
        color="category",
        title="Lowest-Profit Sub-Categories",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with chart_col2:
    fig_scatter = px.scatter(
        sub_perf,
        x="avg_discount_pct",
        y="margin_pct",
        size="sales",
        color="category",
        hover_name="sub_category",
        labels={"avg_discount_pct": "Average Discount (%)", "margin_pct": "Profit Margin (%)"},
        title="Discount Rate vs. Profit Margin",
    )
    fig_scatter.add_hline(y=0, line_dash="dot", line_color="red")
    st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("Sub-Category Breakdown")
st.dataframe(
    sub_perf[["category", "sub_category", "sales", "profit", "avg_discount_pct", "margin_pct"]].round(2),
    use_container_width=True,
)