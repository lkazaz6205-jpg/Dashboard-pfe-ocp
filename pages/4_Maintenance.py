"""Page Maintenance — CBM, Pareto et chaîne anomalie → action."""

from __future__ import annotations

import html

import streamlit as st

from dashboard_shared import (
    SS_DATA_LOADED,
    SS_LANG,
    df_exclude_vibration,
    get_loaded_data,
    render_advanced_maintenance_kpis,
    render_alert_interpretation_actions,
    render_alert_summary_banner,
    render_engine_health_section,
    render_maintenance_action_section,
    render_maintenance_pareto,
    render_maintenance_recommendations,
    render_top_header,
    setup_page,
    t,
)

st.set_page_config(page_title="MainVision — Maintenance", page_icon="🔧", layout="wide")

if SS_LANG not in st.session_state:
    st.session_state[SS_LANG] = "fr"

project_root = setup_page()
render_top_header(project_root, current_page="maintenance")

st.markdown(
    f'<p class="ocp-section-kicker">{html.escape(t("maintenance_page_title"))}</p>',
    unsafe_allow_html=True,
)

final_df, _ = get_loaded_data()
if final_df is None or final_df.empty or not st.session_state.get(SS_DATA_LOADED):
    st.warning(t("msg_load_data_first"))
    st.stop()

work = df_exclude_vibration(final_df)

st.markdown(
    f'<div class="ocp-section-title">{html.escape(t("section_maintenance_analytics"))}</div>',
    unsafe_allow_html=True,
)
render_alert_summary_banner(work)
render_advanced_maintenance_kpis(work)

st.markdown(
    f'<p class="ocp-section-kicker">{html.escape(t("maintenance_cbm_title"))}</p>',
    unsafe_allow_html=True,
)
render_engine_health_section(work)

st.markdown(
    f'<p class="ocp-section-kicker">{html.escape(t("chain_anomaly_to_action"))}</p>',
    unsafe_allow_html=True,
)
render_alert_interpretation_actions(work, max_items=10)

render_maintenance_pareto(work)
render_maintenance_recommendations(work)
render_maintenance_action_section(work, max_items=14)
