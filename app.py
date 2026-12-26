from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl", page_icon="🌙", layout="wide")

st.title("🌙 Zippto Night Owl")
st.caption("Late-night orders: demand, service quality, and contribution margin")

DATA_PATH = Path("outputs/cleaned_launch_orders.csv.gz")
if not DATA_PATH.exists():
    st.error(
        "Processed data not found. Run all cells in Zippto_Night_Owl_Analysis.ipynb "
        "to generate outputs/cleaned_launch_orders.csv, then restart this app."
    )
    st.stop()

@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    data = pd.read_csv(path, parse_dates=["created_at_ist", "order_date"])
    data["is_night"] = data["is_night"].astype(str).str.lower().eq("true")
    data["on_time"] = data["on_time"].astype(str).str.lower().eq("true")
    data["week_number"] = pd.to_numeric(data["week_number"], errors="coerce").astype("Int64")
    return data

df = load_data(str(DATA_PATH))

st.sidebar.header("Filters")
cities = sorted(df["city_clean"].dropna().unique().tolist())
bands = [x for x in df["hour_band"].dropna().unique().tolist()]
weeks = sorted(df["week_number"].dropna().unique().tolist())
groups = sorted(df["experiment_group"].dropna().unique().tolist())

selected_cities = st.sidebar.multiselect("City", cities, default=cities)
selected_bands = st.sidebar.multiselect("Hour band", bands, default=bands)
selected_weeks = st.sidebar.multiselect("Week since launch", weeks, default=weeks)
selected_groups = st.sidebar.multiselect("Experiment group", groups, default=groups)

filtered = df[
    df["city_clean"].isin(selected_cities)
    & df["hour_band"].isin(selected_bands)
    & df["week_number"].isin(selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# Repeat rate is calculated among customers with at least one night order in the filtered data.
filtered_night = filtered.loc[filtered["is_night"]]
night_repeat_counts = filtered_night.groupby("customer_id")["order_id"].nunique()
night_repeat_rate = (
    night_repeat_counts.ge(2).mean() * 100 if len(night_repeat_counts) else 0.0
)
on_time_pct = filtered["on_time"].mean() * 100
aov = filtered["gmv"].mean()
cm_per_order = filtered["contribution_margin"].mean()

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Delivered orders", f"{len(filtered):,}")
k2.metric("GMV", f"₹{filtered['gmv'].sum():,.0f}")
k3.metric("AOV", f"₹{aov:,.2f}")
k4.metric("CM / order", f"₹{cm_per_order:,.2f}")
k5.metric("Night repeat rate", f"{night_repeat_rate:.1f}%")
k6.metric("On-time", f"{on_time_pct:.1f}%")

st.divider()

left, right = st.columns(2)
with left:
    weekly = (
        filtered.groupby(["week_number", "period"], as_index=False)
        .agg(orders=("order_id", "nunique"), gmv=("gmv", "sum"))
    )
    fig = px.line(
        weekly, x="week_number", y="orders", color="period", markers=True,
        title="Delivered orders by week and period"
    )
    fig.update_layout(xaxis_title="Week since launch", yaxis_title="Orders")
    st.plotly_chart(fig, use_container_width=True)

with right:
    city_margin = (
        filtered.groupby("city_clean", as_index=False)
        .agg(cm_per_order=("contribution_margin", "mean"), orders=("order_id", "nunique"))
    )
    fig = px.bar(
        city_margin, x="city_clean", y="cm_per_order",
        hover_data=["orders"], title="Contribution margin per order by city"
    )
    fig.add_hline(y=0, line_dash="dash")
    fig.update_layout(xaxis_title="City", yaxis_title="₹ / order")
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    hour_summary = (
        filtered.groupby("hour_band", as_index=False, observed=True)
        .agg(orders=("order_id", "nunique"), cm_per_order=("contribution_margin", "mean"))
    )
    fig = px.bar(
        hour_summary, x="hour_band", y="cm_per_order",
        hover_data=["orders"], title="Contribution margin by hour band"
    )
    fig.add_hline(y=0, line_dash="dash")
    fig.update_layout(xaxis_title="Hour band (IST)", yaxis_title="₹ / order")
    st.plotly_chart(fig, use_container_width=True)

with right:
    period_summary = (
        filtered.groupby("period", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            gmv=("gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            refund_gmv=("refund_gmv", "sum"),
            on_time_pct=("on_time", "mean"),
            cm_per_order=("contribution_margin", "mean")
        )
    )
    period_summary["on_time_pct"] *= 100
    st.subheader("Night vs day")
    st.dataframe(period_summary, use_container_width=True, hide_index=True)

st.subheader("Order-level drill-down")
drill_cols = [
    "order_id", "customer_id", "city_clean", "created_at_ist", "hour",
    "hour_band", "week_number", "experiment_group", "gmv", "refund_gmv",
    "net_gmv", "discount", "delivery_fee", "rider_cost_per_order",
    "packaging_cost", "night_store_cost_allocated", "contribution_margin",
    "promised_minutes", "delivered_minutes", "on_time"
]
drill_cols = [c for c in drill_cols if c in filtered.columns]
st.dataframe(
    filtered[drill_cols].sort_values("created_at_ist", ascending=False),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Contribution margin uses the supplied 22% gross margin, linked refunds, "
    "delivery fee, rider cost by IST hour, packaging, and night-store cost allocation. "
    "The source notebook contains the data-quality audit and experiment inference."
)
