"""Page Analyse — vues structurées MainVision."""

from __future__ import annotations

import html

import streamlit as st

from dashboard_shared import (
    SS_DATA_LOADED,
    SS_LANG,
    apply_sidebar_filters,
    get_loaded_data,
    render_analyse_page_body,
    render_top_header,
    setup_page,
    t,
)

st.set_page_config(page_title="MainVision — Analyse", page_icon="📈", layout="wide")

if SS_LANG not in st.session_state:
    st.session_state[SS_LANG] = "fr"

project_root = setup_page()
render_top_header(project_root, current_page="analyse")

st.markdown(
    f'<p class="ocp-section-kicker">{html.escape(t("analyse_page_title"))}</p>',
    unsafe_allow_html=True,
)

final_df, _ = get_loaded_data()
if final_df is None or final_df.empty or not st.session_state.get(SS_DATA_LOADED):
    st.warning(t("msg_load_data_first"))
    st.stop()

filtered_df = apply_sidebar_filters(final_df)
scope_df = filtered_df if not filtered_df.empty else final_df

render_analyse_page_body(scope_df, filtered_df)
