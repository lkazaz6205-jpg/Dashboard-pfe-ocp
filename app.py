from pathlib import Path
import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import preprocessing as prep
import anomaly_detection as ad
import interpretation as interp


# -----------------------------
# App config
# -----------------------------
st.set_page_config(page_title="Industrial Loader Anomaly Dashboard", layout="wide")
st.title("Industrial Loader Sensor Anomaly Dashboard")
st.caption("Beginner-friendly monitoring dashboard built with Streamlit + pandas.")


# -----------------------------
# 1) Data source (cloud-friendly)
# -----------------------------
st.sidebar.header("Data source")
st.sidebar.caption("Use uploads (recommended for Streamlit Cloud) or local `data/` files.")

thresholds_upload = st.sidebar.file_uploader(
    "Thresholds Excel file",
    type=["xlsx", "xls"],
    key="thresholds_file",
)
failure_upload = st.sidebar.file_uploader(
    "Failure history Excel file",
    type=["xlsx", "xls"],
    key="failure_file",
)
sensor_upload = st.sidebar.file_uploader(
    "Sensor values Excel file",
    type=["xlsx", "xls"],
    key="sensor_file",
)


def get_data_sources():
    """
    Return file-like objects (uploads) or local fallback paths from ./data.
    """
    if thresholds_upload and failure_upload and sensor_upload:
        return thresholds_upload, failure_upload, sensor_upload

    base = Path(__file__).parent / "data"
    thresholds_file = base / "notification   Alerte Engins.xlsx"
    failure_file = base / "994F1_export_ 31-12-2024 01-01-2026 23-02-2026.xlsx"
    sensor_file = base / "994F1_sensor_valeur_JAN.xlsx"

    if thresholds_file.exists() and failure_file.exists() and sensor_file.exists():
        return str(thresholds_file), str(failure_file), str(sensor_file)

    return None, None, None


@st.cache_data
def load_final_dataframe(thresholds_source, failure_source, sensor_source) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load Excel data, run preprocessing, anomaly detection, and interpretation.
    Returns:
    - final interpreted alerts dataframe
    - thresholds table (for optional chart threshold line)
    """
    # Load raw data
    thresholds_raw = prep.load_thresholds(thresholds_source)
    failure_raw = prep.load_failure_history(failure_source)
    sensor_raw = prep.load_sensor_data(sensor_source)

    # Clean data
    thresholds_clean = prep.preprocess_dataset(thresholds_raw, is_sensor=False)
    failure_clean = prep.preprocess_dataset(failure_raw, is_sensor=False)
    sensor_clean = prep.preprocess_dataset(sensor_raw, is_sensor=True)

    # Detect anomalies and add interpretation
    alerts_df = ad.detect_anomalies(sensor_clean, thresholds_clean)
    final_df = interp.add_failure_interpretation(alerts_df, failure_clean)

    # Ensure timestamp is datetime
    final_df["timestamp"] = pd.to_datetime(final_df["timestamp"], errors="coerce")
    final_df = final_df.dropna(subset=["timestamp"])

    threshold_table = ad.build_threshold_table(thresholds_clean).reset_index(drop=True)
    return final_df, threshold_table


thresholds_source, failure_source, sensor_source = get_data_sources()
if not all([thresholds_source, failure_source, sensor_source]):
    st.info(
        "Upload the 3 required Excel files from the sidebar, or put them inside a local `data/` folder "
        "with their expected filenames."
    )
    st.stop()

try:
    final_df, threshold_table = load_final_dataframe(thresholds_source, failure_source, sensor_source)
except Exception as exc:
    st.error(f"Failed to load/process files: {exc}")
    st.stop()


# -----------------------------
# 2) Filters (sidebar)
# -----------------------------
st.sidebar.header("Filters")

min_date = final_df["timestamp"].min().date()
max_date = final_df["timestamp"].max().date()

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

sensor_options = sorted(final_df["sensor_name"].dropna().astype(str).unique().tolist())
selected_sensors = st.sidebar.multiselect(
    "Sensor name",
    options=sensor_options,
    default=sensor_options[: min(5, len(sensor_options))] if sensor_options else [],
)

level_options = ["Normal", "Warning", "Critical"]
selected_levels = st.sidebar.multiselect(
    "Alert level",
    options=level_options,
    default=["Warning", "Critical"],
)


filtered_df = final_df.copy()

# Date filter
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["timestamp"].dt.date >= start_date)
        & (filtered_df["timestamp"].dt.date <= end_date)
    ]

# Sensor filter
if selected_sensors:
    filtered_df = filtered_df[filtered_df["sensor_name"].isin(selected_sensors)]

# Alert level filter
if selected_levels:
    filtered_df = filtered_df[filtered_df["alert_level"].isin(selected_levels)]


# -----------------------------
# 3) KPI section
# -----------------------------
st.subheader("KPIs")
col1, col2, col3, col4, col5 = st.columns(5)

total_records = len(final_df)
total_alerts = len(final_df[final_df["alert_level"].isin(["Warning", "Critical"])])
warning_count = int((final_df["alert_level"] == "Warning").sum())
critical_count = int((final_df["alert_level"] == "Critical").sum())
sensors_monitored = final_df["sensor_name"].nunique()

col1.metric("Total records", f"{total_records:,}")
col2.metric("Total alerts", f"{total_alerts:,}")
col3.metric("Warning alerts", f"{warning_count:,}")
col4.metric("Critical alerts", f"{critical_count:,}")
col5.metric("Sensors monitored", f"{sensors_monitored:,}")


# -----------------------------
# 4) Alerts table
# -----------------------------
st.subheader("Alerts Table")
table_cols = [
    "timestamp",
    "sensor_name",
    "value",
    "threshold_used",
    "alert_level",
    "possible_failure",
    "interpretation_message",
]
available_cols = [c for c in table_cols if c in filtered_df.columns]
st.dataframe(filtered_df[available_cols], use_container_width=True, height=350)


# -----------------------------
# 5) Charts (Plotly)
# -----------------------------
st.subheader("Sensor Trend Over Time")

if filtered_df.empty:
    st.warning("No data after applying filters. Please adjust filters in the sidebar.")
else:
    # Pick one sensor for a clear trend chart
    chart_sensor = st.selectbox(
        "Select one sensor for trend chart",
        options=sorted(filtered_df["sensor_name"].astype(str).unique().tolist()),
    )

    chart_df = filtered_df[filtered_df["sensor_name"] == chart_sensor].copy()
    chart_df = chart_df.sort_values("timestamp")

    fig = px.line(
        chart_df,
        x="timestamp",
        y="value",
        title=f"Sensor trend: {chart_sensor}",
    )

    # Highlight anomalies (warning + critical)
    anomaly_points = chart_df[chart_df["alert_level"].isin(["Warning", "Critical"])].copy()
    if not anomaly_points.empty:
        colors = anomaly_points["alert_level"].map({"Warning": "orange", "Critical": "red"})
        fig.add_trace(
            go.Scatter(
                x=anomaly_points["timestamp"],
                y=anomaly_points["value"],
                mode="markers",
                name="Anomalies",
                marker=dict(color=colors, size=8, symbol="circle"),
                text=anomaly_points["alert_level"],
                hovertemplate="Time: %{x}<br>Value: %{y}<br>Level: %{text}<extra></extra>",
            )
        )

    # Optional threshold line from matched rule text (example: "max=70.0")
    threshold_text = str(chart_df["threshold_used"].dropna().iloc[0]) if not chart_df.empty else ""
    max_match = re.search(r"max=([0-9]+(?:\.[0-9]+)?)", threshold_text)
    min_match = re.search(r"min=([0-9]+(?:\.[0-9]+)?)", threshold_text)

    if max_match:
        max_value = float(max_match.group(1))
        fig.add_hline(y=max_value, line_dash="dash", line_color="red", annotation_text="Max threshold")
    if min_match:
        min_value = float(min_match.group(1))
        fig.add_hline(y=min_value, line_dash="dash", line_color="green", annotation_text="Min threshold")

    st.plotly_chart(fig, use_container_width=True)

    # Small chart for alerts by level in filtered data
    st.subheader("Alert Levels (Filtered Data)")
    level_counts = filtered_df["alert_level"].value_counts().reset_index()
    level_counts.columns = ["alert_level", "count"]
    fig_bar = px.bar(level_counts, x="alert_level", y="count", color="alert_level", text="count")
    st.plotly_chart(fig_bar, use_container_width=True)


# -----------------------------
# 6) Alert interpretation section
# -----------------------------
st.subheader("Alert interpretation")

interpreted_only = filtered_df[filtered_df["alert_level"].isin(["Warning", "Critical"])].copy()
if interpreted_only.empty:
    st.info("No warning/critical anomalies in current filter selection.")
else:
    show_n = st.slider("Number of interpretation examples", min_value=3, max_value=20, value=8)
    for _, row in interpreted_only.head(show_n).iterrows():
        st.markdown(
            f"- **{row['timestamp']}** | **{row['sensor_name']}** | "
            f"**{row['alert_level']}** -> {row['interpretation_message']}"
        )


st.markdown("---")
st.markdown("Run the app with: `streamlit run app.py`")
