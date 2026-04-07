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
st.markdown(
    """
    <style>
        .stApp {background: radial-gradient(circle at top left, #0f1723 0%, #0a0f17 55%, #070b12 100%); color: #e6edf7;}
        h1, h2, h3 {color: #f4f8ff !important;}
        [data-testid="stSidebar"] {background: #0a1019; border-right: 1px solid #1d2a3a;}
        [data-testid="stSidebar"] * {color: #d6e2f1;}
        .dash-card {
            background: linear-gradient(160deg, #111a28, #0e1622);
            border: 1px solid #1f2f44;
            border-radius: 14px;
            padding: 14px;
            box-shadow: 0 0 0.6rem rgba(53, 121, 222, 0.15);
            margin-bottom: 10px;
        }
        /* KPI row: equal-height tiles (Streamlit columns + inner markdown stretch) */
        div[data-testid="stHorizontalBlock"]:has(.kpi-card) {
            align-items: stretch !important;
        }
        div[data-testid="stHorizontalBlock"]:has(.kpi-card) div[data-testid="column"] {
            display: flex;
            flex-direction: column;
        }
        div[data-testid="stHorizontalBlock"]:has(.kpi-card) div[data-testid="column"] > div {
            flex: 1 1 auto;
            display: flex;
            flex-direction: column;
        }
        div[data-testid="stHorizontalBlock"]:has(.kpi-card) div[data-testid="column"] div[data-testid="stMarkdownContainer"] {
            flex: 1 1 auto;
            display: flex;
            flex-direction: column;
        }
        .dash-card.kpi-card {
            height: 100%;
            min-height: 160px;
            max-height: 160px;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            margin-bottom: 0;
            overflow: hidden;
        }
        .kpi-label {font-size: 0.8rem; color: #9cb0c9; text-transform: uppercase; letter-spacing: 0.5px; line-height: 1.25; min-height: 2.5em;}
        .kpi-value {font-size: 1.7rem; font-weight: 700; color: #f8fbff; margin-top: 0; line-height: 1.15; flex-shrink: 0;}
        .kpi-trend {font-size: 0.8rem; color: #53d769; margin-top: 0; line-height: 1.25; min-height: 2.5em; display: flex; align-items: flex-end;}
        .panel-title {font-size: 1.05rem; font-weight: 700; color: #f4f8ff; margin-bottom: 8px;}
        .alert-item {
            background: #0b1320; border: 1px solid #213248; border-radius: 10px; padding: 8px 10px; margin-bottom: 8px;
        }
        .alert-critical {border-left: 4px solid #ff5a5a;}
        .alert-warning {border-left: 4px solid #ffb020;}
        .alert-normal {border-left: 4px solid #26c281;}
        .alert-title {font-weight: 600; color: #e6edf7; font-size: 0.9rem;}
        .alert-sub {font-size: 0.8rem; color: #9cb0c9;}
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# 1) Data source (auto-select local files + optional upload)
# -----------------------------


def discover_excel_files(root: Path) -> list[str]:
    """All .xlsx / .xls under project root and ./data (deduped, sorted)."""
    found: set[str] = set()
    for pattern in ("*.xlsx", "*.xls"):
        for p in root.glob(pattern):
            found.add(str(p.resolve()))
        data_dir = root / "data"
        if data_dir.is_dir():
            for p in data_dir.glob(pattern):
                found.add(str(p.resolve()))
    return sorted(found)


def auto_pick_excel_paths(paths: list[str]) -> tuple[str | None, str | None, str | None]:
    """
    Heuristic auto-selection: thresholds / failure history / sensor values.
    Picks distinct files when possible.
    """
    labeled = [(p, Path(p).name.lower()) for p in paths]

    def pick_best(
        candidates: list[tuple[str, str]],
        score_fn,
    ) -> str | None:
        best_p: str | None = None
        best_s = -1.0
        for p, low in candidates:
            s = score_fn(low)
            if s > best_s:
                best_s, best_p = s, p
        return best_p if best_s > 0 else None

    def score_threshold(low: str) -> float:
        s = 0.0
        for k in ("notification", "alerte", "threshold", "engins", "seuil"):
            if k in low:
                s += 2.0
        return s

    def score_failure(low: str) -> float:
        if "sensor" in low and "valeur" in low:
            return 0.0
        s = 0.0
        if "export" in low:
            s += 4.0
        for k in ("history", "code", "defaut", "anomal"):
            if k in low:
                s += 1.0
        if "pareto" in low or "copie" in low:
            s -= 3.0
        return s

    def score_sensor(low: str) -> float:
        if "sensor" in low and "valeur" in low:
            return 8.0
        if "sensor" in low:
            return 3.0
        return 0.0

    t = pick_best(labeled, score_threshold)
    used = {t} if t else set()
    rest = [(p, low) for p, low in labeled if p not in used]
    f = pick_best(rest, score_failure)
    if f:
        used.add(f)
    rest2 = [(p, low) for p, low in labeled if p not in used]
    s_path = pick_best(rest2, score_sensor)
    return t, f, s_path


st.sidebar.header("Data source")
project_root = Path(__file__).parent.resolve()
all_excel = discover_excel_files(project_root)
auto_t, auto_f, auto_s = auto_pick_excel_paths(all_excel)


def _index_in_list(items: list[str], preferred: str | None) -> int:
    if preferred and preferred in items:
        return items.index(preferred)
    return 0


data_mode = st.sidebar.radio(
    "How to load files",
    ("Auto (local Excel)", "Upload from computer"),
    horizontal=False,
    help="Auto scans this folder and data/; uploads are for Streamlit Cloud or one-off files.",
)

thresholds_source = failure_source = sensor_source = None

if data_mode == "Auto (local Excel)":
    st.sidebar.caption("Files in this project folder and `data/` are listed; defaults are auto-selected.")
    if not all_excel:
        st.sidebar.warning("No .xlsx / .xls found. Add files to the project folder or use Upload.")
    else:
        def _short_name(path_str: str) -> str:
            return Path(path_str).name

        def_idx_t = _index_in_list(all_excel, auto_t)
        def_idx_f = _index_in_list(all_excel, auto_f)
        def_idx_s = _index_in_list(all_excel, auto_s)

        thresholds_source = st.sidebar.selectbox(
            "Thresholds Excel file",
            options=all_excel,
            index=min(def_idx_t, len(all_excel) - 1),
            format_func=_short_name,
            key="auto_thresholds_path",
        )
        failure_source = st.sidebar.selectbox(
            "Failure history Excel file",
            options=all_excel,
            index=min(def_idx_f, len(all_excel) - 1),
            format_func=_short_name,
            key="auto_failure_path",
        )
        sensor_source = st.sidebar.selectbox(
            "Sensor values Excel file",
            options=all_excel,
            index=min(def_idx_s, len(all_excel) - 1),
            format_func=_short_name,
            key="auto_sensor_path",
        )
else:
    st.sidebar.caption("Choose three files (same as before).")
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
    if thresholds_upload and failure_upload and sensor_upload:
        thresholds_source = thresholds_upload
        failure_source = failure_upload
        sensor_source = sensor_upload


def get_data_sources():
    """Return open file-like uploads or path strings for prep.load_*."""
    return thresholds_source, failure_source, sensor_source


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
        "In the sidebar, choose **Auto (local Excel)** and pick three files (defaults are auto-selected), "
        "or **Upload from computer** and provide all three files."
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


def render_kpi_card(label: str, value: str, hint: str) -> None:
    st.markdown(
        f"""
        <div class="dash-card kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-trend">{hint}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def alert_css_class(level: str) -> str:
    lvl = str(level).lower()
    if lvl == "critical":
        return "alert-critical"
    if lvl == "warning":
        return "alert-warning"
    return "alert-normal"


# -----------------------------
# 3) KPI section
# -----------------------------
st.subheader("Engine Monitoring")
col1, col2, col3, col4, col5 = st.columns(5)

total_records = len(final_df)
total_alerts = len(final_df[final_df["alert_level"].isin(["Warning", "Critical"])])
warning_count = int((final_df["alert_level"] == "Warning").sum())
critical_count = int((final_df["alert_level"] == "Critical").sum())
sensors_monitored = final_df["sensor_name"].nunique()

with col1:
    render_kpi_card("Total records", f"{total_records:,}", "Live stream")
with col2:
    render_kpi_card("Total alerts", f"{total_alerts:,}", "Across selected period")
with col3:
    render_kpi_card("Warning alerts", f"{warning_count:,}", "Medium severity")
with col4:
    render_kpi_card("Critical alerts", f"{critical_count:,}", "Immediate attention")
with col5:
    render_kpi_card("Sensors monitored", f"{sensors_monitored:,}", "Active channels")


# -----------------------------
# 4) Main panel + alerts panel
# -----------------------------
main_col, side_col = st.columns([3.2, 1.25])

with main_col:
    st.markdown('<div class="panel-title">Model Prediction</div>', unsafe_allow_html=True)

    if filtered_df.empty:
        st.warning("No data after applying filters. Please adjust filters in the sidebar.")
    else:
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
            template="plotly_dark",
        )

        # Highlight anomalies (warning + critical)
        anomaly_points = chart_df[chart_df["alert_level"].isin(["Warning", "Critical"])].copy()
        if not anomaly_points.empty:
            colors = anomaly_points["alert_level"].map({"Warning": "#ffb020", "Critical": "#ff5a5a"})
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
            fig.add_hline(y=max_value, line_dash="dash", line_color="#ff5a5a", annotation_text="Max threshold")
        if min_match:
            min_value = float(min_match.group(1))
            fig.add_hline(y=min_value, line_dash="dash", line_color="#26c281", annotation_text="Min threshold")

        fig.update_layout(
            paper_bgcolor="#101a29",
            plot_bgcolor="#0e1725",
            margin=dict(l=10, r=10, t=50, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="panel-title">Alert Levels (Filtered Data)</div>', unsafe_allow_html=True)
        level_counts = filtered_df["alert_level"].value_counts().reset_index()
        level_counts.columns = ["alert_level", "count"]
        fig_bar = px.bar(
            level_counts,
            x="alert_level",
            y="count",
            color="alert_level",
            text="count",
            color_discrete_map={"Normal": "#26c281", "Warning": "#ffb020", "Critical": "#ff5a5a"},
            template="plotly_dark",
        )
        fig_bar.update_layout(
            paper_bgcolor="#101a29",
            plot_bgcolor="#0e1725",
            margin=dict(l=10, r=10, t=20, b=10),
            showlegend=False,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with side_col:
    st.markdown('<div class="panel-title">Alerts</div>', unsafe_allow_html=True)
    recent_alerts = (
        filtered_df[filtered_df["alert_level"].isin(["Warning", "Critical"])]
        .sort_values("timestamp", ascending=False)
        .head(8)
    )
    if recent_alerts.empty:
        st.markdown('<div class="dash-card">No active warning/critical alerts.</div>', unsafe_allow_html=True)
    else:
        for _, row in recent_alerts.iterrows():
            st.markdown(
                f"""
                <div class="alert-item {alert_css_class(row['alert_level'])}">
                    <div class="alert-title">{row['sensor_name']}</div>
                    <div class="alert-sub">{row['alert_level']} | value={row['value']}</div>
                    <div class="alert-sub">{row['timestamp']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# -----------------------------
# 5) Alert interpretation + table
# -----------------------------
st.markdown('<div class="panel-title">Alert Interpretation</div>', unsafe_allow_html=True)

interpreted_only = filtered_df[filtered_df["alert_level"].isin(["Warning", "Critical"])].copy()
if interpreted_only.empty:
    st.info("No warning/critical anomalies in current filter selection.")
else:
    show_n = st.slider("Number of interpretation examples", min_value=3, max_value=20, value=8)
    for _, row in interpreted_only.head(show_n).iterrows():
        st.markdown(
            f"""
            <div class="dash-card">
                <div class="alert-title">{row['sensor_name']} - {row['alert_level']}</div>
                <div class="alert-sub">{row['timestamp']}</div>
                <div style="margin-top:6px;">{row['interpretation_message']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown('<div class="panel-title">Alerts Table</div>', unsafe_allow_html=True)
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
st.dataframe(filtered_df[available_cols], use_container_width=True, height=320)

st.markdown("---")
st.markdown("Run the app with: `streamlit run app.py`")
