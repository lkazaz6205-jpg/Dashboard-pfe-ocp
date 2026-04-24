"""Page Alertes — liste filtrable et recommandations."""

from __future__ import annotations

import html

import streamlit as st

from dashboard_shared import (
    SS_DATA_LOADED,
    SS_LANG,
    _recommended_action,
    apply_sidebar_filters,
    df_exclude_vibration,
    get_loaded_data,
    render_alert_summary_banner,
    render_top_header,
    setup_page,
    style_alerts_dataframe,
    t,
)

st.set_page_config(page_title="MainVision — Alertes", page_icon="🔔", layout="wide")

if SS_LANG not in st.session_state:
    st.session_state[SS_LANG] = "fr"

project_root = setup_page()
render_top_header(project_root, current_page="alertes")

st.markdown(
    f'<p class="ocp-section-kicker">{t("alertes_page_title")}</p>',
    unsafe_allow_html=True,
)

final_df, _ = get_loaded_data()
if final_df is None or final_df.empty or not st.session_state.get(SS_DATA_LOADED):
    st.warning(t("msg_load_data_first"))
    st.stop()

filtered_df = apply_sidebar_filters(final_df)
scope_df = filtered_df if not filtered_df.empty else final_df

render_alert_summary_banner(df_exclude_vibration(scope_df))

st.markdown(
    f'<div class="ocp-section-title">{html.escape(t("section_table"))}</div>',
    unsafe_allow_html=True,
)

d = df_exclude_vibration(scope_df)
active = d[d["alert_level"].isin(["Warning", "Critical"])].copy().sort_values("timestamp", ascending=False)

q = st.text_input(t("alert_search_label"), value="", key="alertes_search_sensor")
if q.strip():
    active = active[active["sensor_name"].astype(str).str.contains(q.strip(), case=False, na=False)]

if active.empty:
    st.info(t("no_recent_alerts"))
    st.stop()

active["seuil / règle"] = active["threshold_used"].astype(str)
active[t("col_recommendation")] = active["alert_level"].map(lambda x: _recommended_action(str(x)))
active[t("col_threshold_breach")] = active.apply(
    lambda r: f"{r.get('value', '—')} vs {r.get('threshold_used', '—')}",
    axis=1,
)

show_cols = [
    "timestamp",
    "sensor_name",
    "value",
    t("col_threshold_breach"),
    "alert_level",
    "possible_failure",
    t("col_recommendation"),
]
show_cols = [c for c in show_cols if c in active.columns]
view = active[show_cols].copy()

st.markdown('<div class="ocp-table-wrap">', unsafe_allow_html=True)
try:
    st.dataframe(style_alerts_dataframe(view), use_container_width=True, height=420, hide_index=True)
except Exception:
    st.dataframe(view, use_container_width=True, height=420, hide_index=True)
st.markdown("</div>", unsafe_allow_html=True)
