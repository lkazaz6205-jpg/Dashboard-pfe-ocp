"""Page Accueil — synthèse exécutive MainVision."""

from __future__ import annotations

import html

import streamlit as st

from dashboard_shared import (
    SS_DATA_LOADED,
    SS_LANG,
    get_loaded_data,
    render_accueil_kpi_mainvision,
    render_landing_hero,
    render_mainvision_feature_cards,
    render_top_header,
    setup_page,
    t,
)

st.set_page_config(page_title="MainVision — Accueil", page_icon="🏠", layout="wide")

if SS_LANG not in st.session_state:
    st.session_state[SS_LANG] = "fr"

project_root = setup_page()
render_top_header(project_root, current_page="accueil")

st.markdown(
    f'<p class="ocp-section-kicker">{html.escape(t("accueil_page_title"))}</p>',
    unsafe_allow_html=True,
)

render_landing_hero(project_root)
render_mainvision_feature_cards()

st.markdown(
    f'<p class="ocp-section-kicker" style="margin-top:1.25rem;">{html.escape(t("section_kpi"))}</p>',
    unsafe_allow_html=True,
)

final_df, _ = get_loaded_data()
if final_df is not None and not final_df.empty and st.session_state.get(SS_DATA_LOADED):
    render_accueil_kpi_mainvision(final_df)
else:
    render_accueil_kpi_mainvision(None)
