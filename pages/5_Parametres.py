"""Page Paramètres — langue (rappel) et résumé de configuration."""

from __future__ import annotations

import html

import streamlit as st

from dashboard_shared import SS_DATA_LOADED, SS_FAIL_LABEL, SS_LANG, SS_SENS_LABEL, SS_THRESH_LABEL, render_top_header, setup_page, t

st.set_page_config(page_title="MainVision — Paramètres", page_icon="⚙️", layout="wide")

if SS_LANG not in st.session_state:
    st.session_state[SS_LANG] = "fr"

project_root = setup_page()
render_top_header(project_root, current_page="parametres")

st.markdown(
    f'<p class="ocp-section-kicker">{html.escape(t("settings_page_title"))}</p>',
    unsafe_allow_html=True,
)
st.markdown(f"<p style='color:#5E6A71;max-width:42rem'>{html.escape(t('settings_intro'))}</p>", unsafe_allow_html=True)

if st.session_state.get(SS_DATA_LOADED):
    st.success(
        f"**{t('source_selected_summary')}** — "
        f"{t('file_thresholds')}: `{st.session_state.get(SS_THRESH_LABEL, '—')}` · "
        f"{t('file_failure')}: `{st.session_state.get(SS_FAIL_LABEL, '—')}` · "
        f"{t('file_sensor')}: `{st.session_state.get(SS_SENS_LABEL, '—')}`"
    )
else:
    st.info(t("landing_no_data_cta"))
