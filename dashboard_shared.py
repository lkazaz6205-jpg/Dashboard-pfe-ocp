"""
Shared UI, translations, and helpers for the multipage OCP-style dashboard.

Import this module from app.py and from every file in pages/.
"""


from __future__ import annotations

import base64
import html
import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from data_loader import load_pipeline

# ----- Session state keys (same data for every page) -----
SS_LANG = "lang"
SS_DATA_LOADED = "data_loaded"
SS_FINAL_DF = "final_df"
SS_THRESHOLD_TABLE = "threshold_table"
# How to reload: "path" or "bytes"
SS_SOURCE_KIND = "source_kind"
SS_THRESH = "thresholds_src"
SS_FAIL = "failure_src"
SS_SENS = "sensor_src"
# Display names for the Source page summary
SS_THRESH_LABEL = "thresholds_label"
SS_FAIL_LABEL = "failure_label"
SS_SENS_LABEL = "sensor_label"

# -----------------------------------------------------------------------------
# OCP-inspired palette + premium landing (reference: https://www.ocpgroup.ma/fr)
# -----------------------------------------------------------------------------
COLOR_PRIMARY = "#0F6B50"
COLOR_BRIGHT_GREEN = "#1FA64A"
COLOR_PRIMARY_DARK = "#0A4F3C"
COLOR_LIGHT_GREEN = "#EAF5F0"
COLOR_ACCENT_GREEN = "#2E8B57"
COLOR_WHITE = "#FFFFFF"
COLOR_BG_PAGE = "#F6F7F5"
COLOR_TEXT = "#1E2A2F"
COLOR_TEXT_MUTED = "#5E6A71"
COLOR_WARNING = "#F4A261"
COLOR_CRITICAL = "#D62828"
COLOR_ORANGE = "#E87722"
COLOR_ORANGE_SOFT = "#FFF4EC"
COLOR_SURFACE = "#EEF1EE"
COLOR_NAV_MUTED = "#6B7280"

# Internal keys for data-mode radio (avoid comparing translated strings)
DATA_MODE_AUTO = "auto"
DATA_MODE_UPLOAD = "upload"


def get_translations() -> dict[str, dict[str, str]]:
    """All UI strings for French and English — extend by adding keys here."""
    return {
        "fr": {
            "page_browser_title": "OCP — Tableau de bord anomalies",
            "hero_title": "Tableau de bord des anomalies – Chargeuse industrielle",
            "hero_subtitle": (
                "Surveillance intelligente des capteurs, détection des anomalies "
                "et interprétation des alertes"
            ),
            "lang_section": "Langue",
            "lang_fr": "Français",
            "lang_en": "English",
            "badge_lang_fr": "FR",
            "badge_lang_en": "EN",
            "lang_select_short": "Langue",
            "sidebar_lang_hint": "La pastille en haut à droite indique la langue active.",
            "lang_switch_short": "FR / EN",
            "nav_home": "Accueil",
            "nav_analytics": "Analyse",
            "nav_alerts": "Alertes",
            "nav_maintenance": "Maintenance",
            "nav_settings": "Paramètres",
            "brand_mainvision": "MainVision",
            "brand_tagline": "Surveillance industrielle & maintenance prédictive",
            "executive_summary_kicker": "Synthèse exécutive",
            "hero_exec_body": (
                "Indice de santé moteur, anomalies critiques et tendances — "
                "une vue dense pour prioriser les interventions sur la chargeuse."
            ),
            "feature_card_detect_title": "Détecte",
            "feature_card_detect_desc": "Signaux capteurs hors plage et écarts statistiques visibles instantanément.",
            "feature_card_prior_title": "Priorise",
            "feature_card_prior_desc": "Gravité, capteurs impactés et causes récurrentes classées pour l’action.",
            "feature_card_interp_title": "Interprète",
            "feature_card_interp_desc": "Lien données → panne probable → recommandation d’intervention.",
            "kpi_engine_health_short": "Engine Health Index",
            "kpi_rows_loaded": "Données chargées",
            "kpi_volume_analyzed": "Volume analysé",
            "kpi_hours_analyzed": "Heures moteur analysées",
            "kpi_active_sensors": "Capteurs actifs",
            "kpi_measures_treated": "Mesures traitées",
            "kpi_alerts_detected": "Alertes détectées",
            "kpi_active_params": "Paramètres actifs",
            "kpi_machines_tracked": "Machines suivies",
            "kpi_total_sensor_measures": "Total mesures capteurs",
            "section_structured_analysis": "Analyse structurée",
            "section_telemetry_monitoring": "Monitoring télémétrique & seuils statistiques",
            "section_sensor_chart": "Graphe par capteur",
            "section_business_interpretation": "Interprétation métier",
            "chart_anomaly_trend": "Tendance temporelle des anomalies",
            "chart_severity_donut": "Critique vs avertissement",
            "bar_top_anomaly_sensors": "Top capteurs (anomalies)",
            "bar_top_causes": "Top causes probables",
            "table_top_codes": "Top codes / paramètres",
            "pareto_failures": "Pareto des défaillances",
            "temporal_understanding": "Compréhension temporelle",
            "maintenance_cbm_title": "Diagnostic CBM",
            "chain_anomaly_to_action": "Chaîne anomalie → panne → action",
            "filters_panel_title": "Filtres d’analyse",
            "filters_panel_hint": "Période, capteurs et niveaux — affichés ici pour garder la barre latérale dédiée aux sources.",
            "placeholder_no_data_short": "—",
            "settings_page_title": "Paramètres",
            "settings_intro": "Langue via l’entête. Les fichiers Excel se configurent dans la barre latérale « Source des données ».",
            "alert_search_label": "Rechercher (capteur)",
            "col_threshold_breach": "Seuil dépassé",
            "col_recommendation": "Recommandation",
            "severity_share": "Répartition sévérité",
            "analyse_kpi_banner": "Indicateurs de l’analyse",
            "telemetry_chart_title": "Signal capteur & seuils dynamiques",
            "hero_land_title": "Analyse intelligente des anomalies industrielles",
            "hero_stack_1": "Détecte",
            "hero_stack_2": "Priorise",
            "hero_stack_3": "Interprète",
            "hero_land_subtitle": (
                "Transformez les données capteurs en décisions de maintenance claires et exploitables."
            ),
            "hero_badge_realtime": "Temps réel",
            "hero_badge_actionable": "Décisions actionnables",
            "hero_loader_placeholder_title": "Visuel chargeuse",
            "hero_loader_placeholder_hint": (
                "Ajoutez une image PNG : `assets/loader.png` ou `assets/chargeuse.png` à côté de app.py."
            ),
            "sidebar_data": "Source des données",
            "data_mode_label": "Mode de chargement",
            "mode_auto": "Automatique (fichiers locaux)",
            "mode_upload": "Téléverser depuis l’ordinateur",
            "data_mode_help": "Le mode auto parcourt ce dossier et data/ ; le téléversement sert au cloud Streamlit.",
            "caption_auto": "Fichiers du projet et du dossier `data/` ; sélection par défaut automatique.",
            "caption_upload": "Choisissez les trois fichiers Excel.",
            "warn_no_excel": "Aucun .xlsx / .xls trouvé. Ajoutez des fichiers ou utilisez le téléversement.",
            "file_thresholds": "Fichier seuils (Excel)",
            "file_failure": "Fichier historique des pannes (Excel)",
            "file_sensor": "Fichier valeurs capteurs (Excel)",
            "sidebar_filters": "Filtres",
            "date_range": "Plage de dates",
            "sensor_name": "Capteur",
            "alert_level_filter": "Niveau d’alerte",
            "level_normal": "Normal",
            "level_warning": "Avertissement",
            "level_critical": "Critique",
            "section_kpi": "Indicateurs clés",
            "kpi_total_records": "Enregistrements",
            "kpi_total_alerts": "Alertes totales",
            "kpi_warnings": "Alertes avertissement",
            "kpi_critical": "Alertes critiques",
            "kpi_sensors": "Capteurs suivis",
            "kpi_hint_live": "Flux en direct",
            "kpi_hint_period": "Sur la période filtrée",
            "kpi_hint_medium": "Sévérité moyenne",
            "kpi_hint_urgent": "Attention requise",
            "kpi_hint_channels": "Canaux actifs",
            "section_model": "Évolution du capteur",
            "chart_pick_sensor": "Capteur pour le graphique",
            "chart_title_trend": "Tendance — {sensor}",
            "trace_anomalies": "Anomalies",
            "threshold_max": "Seuil max",
            "threshold_min": "Seuil min",
            "section_levels_chart": "Répartition des niveaux d’alerte (données filtrées)",
            "sidebar_recent": "Alertes récentes",
            "no_recent_alerts": "Aucune alerte avertissement / critique récente.",
            "section_interpretation": "Interprétation des alertes",
            "no_interpretations": "Aucune anomalie avertissement / critique avec les filtres actuels.",
            "slider_interpret_n": "Nombre d’exemples d’interprétation",
            "section_table": "Tableau des alertes",
            "msg_no_files": (
                "Dans la barre latérale, choisissez **Automatique** et trois fichiers "
                "(sélection par défaut), ou **Téléverser** et fournissez les trois fichiers."
            ),
            "msg_load_error": "Échec du chargement ou du traitement : {error}",
            "loading_data": "Chargement et analyse des données…",
            "empty_filtered": "Aucune donnée après filtrage. Ajustez les filtres dans la barre latérale.",
            "footer_line1": "Tableau de bord anomalies — style inspiré de la charte OCP Group.",
            "footer_line2": "Données traitées localement. Usage interne / démonstration.",
            "run_hint": "Lancer avec : `streamlit run app.py`",
            "storytelling_summary": (
                "L’interface transforme des milliers de lignes de données en priorités de maintenance exploitables."
            ),
            "insight_slide_title": "Preuve n°1 : Analyse des anomalies – Chargeuse industrielle",
            "insight_slide_subtitle": (
                "Synthèse exécutive : volumes analysés, gravité des alertes et causes les plus fréquentes "
                "pour prioriser la maintenance."
            ),
            "section_storytelling": "Couche analyse & narration",
            "section_operational": "Pilotage opérationnel",
            "insight_vol_title": "Volume analysé",
            "insight_vol_lead": "{anomalies} anomalies détectées",
            "insight_vol_detail": "sur {records} enregistrements analysés dans la vue courante.",
            "insight_sev_title": "Priorité critique",
            "insight_sev_body": (
                "Identification de {critical} anomalie(s) critique(s) nécessitant une attention immédiate."
            ),
            "insight_pareto_title": "Causes dominantes",
            "insight_pareto_lead": "Les causes les plus fréquentes (niveaux avertissement & critique) :",
            "insight_pareto_none": "Pas assez de données pour estimer un top causes dans cette vue.",
            "panel_recent_alerts": "Dernières alertes",
            "interp_level_critical": "CRITIQUE",
            "interp_level_warning": "AVERTISSEMENT",
            "interp_label_sensor": "Capteur",
            "interp_label_time": "Heure",
            "interp_label_cause": "Cause probable",
            "page_title_landing": "OCP MaintVision — Accueil",
            "nav_source": "Source des données",
            "landing_nav_sidebar_hint": (
                "Utilisez le menu en haut pour ouvrir **Accueil**, **Analyse**, **Alertes**, "
                "**Maintenance** ou **Source des données**."
            ),
            "landing_app_intro": (
                "**MaintVision** — tableau de bord de détection d’anomalies et d’aide à la décision "
                "maintenance pour la chargeuse industrielle. Les indicateurs ci-dessous reflètent "
                "le jeu de données actuellement chargé."
            ),
            "landing_no_data_cta": (
                "Aucune donnée chargée. Utilisez le panneau de configuration à gauche pour sélectionner "
                "sélectionnez les trois fichiers Excel, puis cliquez sur **Appliquer la source**."
            ),
            "accueil_page_title": "Accueil — Synthèse exécutive",
            "analyse_page_title": "Analyse",
            "alertes_page_title": "Alertes",
            "maintenance_page_title": "Maintenance",
            "source_page_title": "Source des données",
            "source_page_intro": (
                "Configurez ici uniquement les fichiers d’entrée. Aucun graphique sur cette page : "
                "après chargement, les autres pages utilisent les mêmes données."
            ),
            "source_apply_btn": "Appliquer la source / Charger les données",
            "source_selected_summary": "Fichiers sélectionnés",
            "source_success": "Données chargées. Vous pouvez ouvrir Analyse, Alertes ou Maintenance.",
            "source_need_three": "Veuillez fournir les trois fichiers (seuils, historique pannes, capteurs).",
            "source_section_thresholds": "Fichier des seuils",
            "source_section_failure": "Fichier historique des pannes",
            "source_section_sensor": "Fichier valeurs capteurs",
            "msg_load_data_first": "Chargez d’abord les données depuis le panneau de configuration à gauche.",
            "section_maintenance_analytics": "Analyse maintenance",
            "maint_pareto_title": "Causes récurrentes (Pareto — alertes avertissement & critique)",
            "maint_pareto_empty": "Pas assez de causes identifiées dans les données chargées.",
            "maint_reco_title": "Recommandations",
            "maint_reco_intro": "À partir des causes dominantes, actions possibles :",
            "maint_reco_generic": "Planifier une inspection ciblée, vérifier l’historique d’intervention et ajuster les seuils si besoin.",
            "section_alert_summary": "Synthèse des alertes critiques",
            "sum_critical_alerts": "Alertes critiques",
            "sum_warning_alerts": "Alertes avertissement",
            "sum_recent_anomaly": "Dernière anomalie",
            "sum_most_affected_sensor": "Capteur le plus impacté",
            "kpi_engine_health_index": "Engine Health Index",
            "kpi_sensors_out_threshold": "Capteurs hors seuil",
            "kpi_related_failures": "Pannes possibles liées",
            "kpi_last_anomaly": "Dernière anomalie détectée",
            "section_engine_health": "Engine Health (moteur thermique)",
            "eng_temp": "Température",
            "eng_pressure": "Pression",
            "eng_level": "Niveau",
            "eng_electrical": "Valeurs électriques",
            "eng_current_value": "Valeur actuelle",
            "eng_threshold": "Seuil",
            "eng_status": "Statut",
            "section_alert_interpret_advanced": "Interprétation des alertes (maintenance)",
            "interp_threshold_exceeded": "Seuil dépassé",
            "interp_recommended_action": "Action recommandée",
            "action_monitor": "Surveiller",
            "action_inspect": "Inspecter",
            "action_schedule": "Planifier maintenance",
            "action_immediate": "Intervention immédiate",
            "no_active_alerts_action": "Aucune alerte active à interpréter.",
            "section_maintenance_actions": "Actions de maintenance prioritaires",
            "action_reco_for": "Action recommandée pour",
            "action_none": "Aucune action urgente. Continuer la surveillance.",
        },
        "en": {
            "page_browser_title": "OCP — Anomaly Dashboard",
            "hero_title": "Industrial Loader Anomaly Dashboard",
            "hero_subtitle": (
                "Smart sensor monitoring, anomaly detection, and alert interpretation"
            ),
            "lang_section": "Language",
            "lang_fr": "Français",
            "lang_en": "English",
            "badge_lang_fr": "FR",
            "badge_lang_en": "EN",
            "lang_select_short": "Language",
            "sidebar_lang_hint": "The top-right circle shows the active language.",
            "lang_switch_short": "FR / EN",
            "nav_home": "Home",
            "nav_analytics": "Analytics",
            "nav_alerts": "Alerts",
            "nav_maintenance": "Maintenance",
            "nav_settings": "Settings",
            "brand_mainvision": "MainVision",
            "brand_tagline": "Industrial monitoring & predictive maintenance",
            "executive_summary_kicker": "Executive summary",
            "hero_exec_body": (
                "Engine health index, critical anomalies and trends — a dense view to prioritize loader interventions."
            ),
            "feature_card_detect_title": "Detect",
            "feature_card_detect_desc": "Sensor signals out of range and statistical deviations surfaced instantly.",
            "feature_card_prior_title": "Prioritize",
            "feature_card_prior_desc": "Severity, impacted sensors and recurring causes ranked for action.",
            "feature_card_interp_title": "Interpret",
            "feature_card_interp_desc": "Data → likely failure → maintenance recommendation.",
            "kpi_engine_health_short": "Engine Health Index",
            "kpi_rows_loaded": "Rows loaded",
            "kpi_volume_analyzed": "Volume analyzed",
            "kpi_hours_analyzed": "Engine hours analyzed",
            "kpi_active_sensors": "Active sensors",
            "kpi_measures_treated": "Measures processed",
            "kpi_alerts_detected": "Alerts detected",
            "kpi_active_params": "Active parameters",
            "kpi_machines_tracked": "Machines tracked",
            "kpi_total_sensor_measures": "Total sensor measures",
            "section_structured_analysis": "Structured analysis",
            "section_telemetry_monitoring": "Telemetry monitoring & statistical thresholds",
            "section_sensor_chart": "Sensor chart",
            "section_business_interpretation": "Business interpretation",
            "chart_anomaly_trend": "Temporal anomaly trend",
            "chart_severity_donut": "Critical vs warning",
            "bar_top_anomaly_sensors": "Top sensors (anomalies)",
            "bar_top_causes": "Top likely causes",
            "table_top_codes": "Top codes / parameters",
            "pareto_failures": "Failure Pareto",
            "temporal_understanding": "Temporal understanding",
            "maintenance_cbm_title": "CBM diagnostic",
            "chain_anomaly_to_action": "Anomaly → failure → action",
            "filters_panel_title": "Analysis filters",
            "filters_panel_hint": "Period, sensors and levels — shown here so the sidebar stays for data sources.",
            "placeholder_no_data_short": "—",
            "settings_page_title": "Settings",
            "settings_intro": "Language via the header. Configure Excel files in the left sidebar under Data sources.",
            "alert_search_label": "Search (sensor)",
            "col_threshold_breach": "Threshold exceeded",
            "col_recommendation": "Recommendation",
            "severity_share": "Severity mix",
            "analyse_kpi_banner": "Analysis KPIs",
            "telemetry_chart_title": "Sensor signal & dynamic thresholds",
            "hero_land_title": "Smart industrial anomaly analytics",
            "hero_stack_1": "Detect",
            "hero_stack_2": "Prioritize",
            "hero_stack_3": "Interpret",
            "hero_land_subtitle": (
                "Transform sensor data into clear and actionable maintenance decisions."
            ),
            "hero_badge_realtime": "Real-time",
            "hero_badge_actionable": "Actionable insight",
            "hero_loader_placeholder_title": "Loader visual",
            "hero_loader_placeholder_hint": (
                "Add a PNG image at `assets/loader.png` or `assets/chargeuse.png` next to app.py."
            ),
            "sidebar_data": "Data source",
            "data_mode_label": "How to load files",
            "mode_auto": "Auto (local Excel)",
            "mode_upload": "Upload from computer",
            "data_mode_help": "Auto scans this folder and data/; uploads work on Streamlit Cloud.",
            "caption_auto": "Files in this project and `data/` folder; defaults are auto-selected.",
            "caption_upload": "Choose all three Excel files.",
            "warn_no_excel": "No .xlsx / .xls found. Add files to the project or use Upload.",
            "file_thresholds": "Thresholds Excel file",
            "file_failure": "Failure history Excel file",
            "file_sensor": "Sensor values Excel file",
            "sidebar_filters": "Filters",
            "date_range": "Date range",
            "sensor_name": "Sensor name",
            "alert_level_filter": "Alert level",
            "level_normal": "Normal",
            "level_warning": "Warning",
            "level_critical": "Critical",
            "section_kpi": "Key indicators",
            "kpi_total_records": "Total records",
            "kpi_total_alerts": "Total alerts",
            "kpi_warnings": "Warning alerts",
            "kpi_critical": "Critical alerts",
            "kpi_sensors": "Sensors monitored",
            "kpi_hint_live": "Live stream",
            "kpi_hint_period": "Across filtered period",
            "kpi_hint_medium": "Medium severity",
            "kpi_hint_urgent": "Immediate attention",
            "kpi_hint_channels": "Active channels",
            "section_model": "Sensor trend",
            "chart_pick_sensor": "Sensor for trend chart",
            "chart_title_trend": "Trend — {sensor}",
            "trace_anomalies": "Anomalies",
            "threshold_max": "Max threshold",
            "threshold_min": "Min threshold",
            "section_levels_chart": "Alert levels (filtered data)",
            "sidebar_recent": "Recent alerts",
            "no_recent_alerts": "No active warning or critical alerts.",
            "section_interpretation": "Alert interpretation",
            "no_interpretations": "No warning/critical anomalies for the current filters.",
            "slider_interpret_n": "Number of interpretation examples",
            "section_table": "Alerts table",
            "msg_no_files": (
                "In the sidebar, choose **Auto (local Excel)** and pick three files "
                "(defaults are auto-selected), or **Upload from computer** and provide all three."
            ),
            "msg_load_error": "Failed to load or process files: {error}",
            "loading_data": "Loading and analyzing data…",
            "empty_filtered": "No data after filters. Adjust filters in the sidebar.",
            "footer_line1": "Anomaly dashboard — visual style inspired by OCP Group branding.",
            "footer_line2": "Data processed locally. Internal / demonstration use.",
            "run_hint": "Run with: `streamlit run app.py`",
            "storytelling_summary": (
                "The interface transforms raw data into actionable maintenance insights."
            ),
            "insight_slide_title": "Proof #1: Structured Anomaly Analysis – Industrial Loader",
            "insight_slide_subtitle": (
                "Executive summary: analyzed volumes, alert severity, and most frequent causes "
                "to prioritize maintenance."
            ),
            "section_storytelling": "Analysis & storytelling layer",
            "section_operational": "Operational dashboard",
            "insight_vol_title": "Analyzed volume",
            "insight_vol_lead": "{anomalies} anomalies detected",
            "insight_vol_detail": "across {records} records in the current view.",
            "insight_sev_title": "Critical priority",
            "insight_sev_body": (
                "Identification of {critical} critical anomaly(ies) requiring immediate attention."
            ),
            "insight_pareto_title": "Dominant causes",
            "insight_pareto_lead": "Most frequent underlying causes (warning & critical):",
            "insight_pareto_none": "Not enough data to rank top causes in this view.",
            "panel_recent_alerts": "Recent alerts",
            "interp_level_critical": "CRITICAL",
            "interp_level_warning": "WARNING",
            "interp_label_sensor": "Sensor",
            "interp_label_time": "Time",
            "interp_label_cause": "Likely cause",
            "page_title_landing": "OCP MaintVision — Home",
            "nav_source": "Data source",
            "landing_nav_sidebar_hint": (
                "Use the top menu to open **Accueil**, **Analyse**, **Alertes**, "
                "**Maintenance**, or **Source des données**."
            ),
            "landing_app_intro": (
                "**MaintVision** — anomaly detection and maintenance decision support for the industrial loader. "
                "The KPIs below reflect the dataset currently loaded in memory."
            ),
            "landing_no_data_cta": (
                "No data loaded yet. Use the left configuration panel to pick the three Excel files, "
                "then click **Apply data source**."
            ),
            "accueil_page_title": "Home — Executive summary",
            "analyse_page_title": "Analytics",
            "alertes_page_title": "Alerts",
            "maintenance_page_title": "Maintenance",
            "source_page_title": "Data source",
            "source_page_intro": (
                "Configure input files only. This page has no charts — after loading, all other pages share the same data."
            ),
            "source_apply_btn": "Apply data source / Load data",
            "source_selected_summary": "Selected files",
            "source_success": "Data loaded. You can open Analytics, Alerts, or Maintenance.",
            "source_need_three": "Please provide all three files (thresholds, failure history, sensor values).",
            "source_section_thresholds": "Thresholds file",
            "source_section_failure": "Failure history file",
            "source_section_sensor": "Sensor values file",
            "msg_load_data_first": "Load data first from the configuration panel on the left.",
            "section_maintenance_analytics": "Maintenance analytics",
            "maint_pareto_title": "Top recurring causes (Pareto — warning & critical alerts)",
            "maint_pareto_empty": "Not enough identified causes in the loaded data.",
            "maint_reco_title": "Recommendations",
            "maint_reco_intro": "Based on dominant causes, possible actions:",
            "maint_reco_generic": "Schedule targeted inspection, review intervention history, and adjust thresholds if appropriate.",
            "section_alert_summary": "Critical alert summary",
            "sum_critical_alerts": "Critical alerts",
            "sum_warning_alerts": "Warning alerts",
            "sum_recent_anomaly": "Most recent anomaly",
            "sum_most_affected_sensor": "Most affected sensor",
            "kpi_engine_health_index": "Engine Health Index",
            "kpi_sensors_out_threshold": "Sensors Out of Threshold",
            "kpi_related_failures": "Possible Related Failures",
            "kpi_last_anomaly": "Last Detected Anomaly",
            "section_engine_health": "Engine Health (thermal engine)",
            "eng_temp": "Temperature",
            "eng_pressure": "Pressure",
            "eng_level": "Level",
            "eng_electrical": "Electrical values",
            "eng_current_value": "Current value",
            "eng_threshold": "Threshold",
            "eng_status": "Status",
            "section_alert_interpret_advanced": "Alert interpretation (maintenance)",
            "interp_threshold_exceeded": "Threshold exceeded",
            "interp_recommended_action": "Recommended action",
            "action_monitor": "Monitor",
            "action_inspect": "Inspect",
            "action_schedule": "Schedule maintenance",
            "action_immediate": "Immediate intervention",
            "no_active_alerts_action": "No active alert to interpret.",
            "section_maintenance_actions": "Prioritized maintenance actions",
            "action_reco_for": "Recommended action for",
            "action_none": "No urgent action. Continue monitoring.",
        },
    }


TRANSLATIONS = get_translations()


def _asset_search_paths(project_root: Path) -> list[Path]:
    return [project_root / "public" / "assets", project_root / "assets"]


def resolve_brand_logo_path(project_root: Path) -> Path | None:
    for d in _asset_search_paths(project_root):
        p = d / "ocp_logo.png"
        if p.is_file():
            return p
    return None


def df_exclude_vibration(df: pd.DataFrame) -> pd.DataFrame:
    """Exclude vibration sensors from analytics (project constraint)."""
    if df is None or df.empty or "sensor_name" not in df.columns:
        return df
    s = df["sensor_name"].astype(str).str.lower()
    mask = ~s.str.contains(r"vibrat", na=False)
    return df.loc[mask].copy()


def compute_engine_health_index(scope_df: pd.DataFrame) -> float:
    """0–100 index: lower when critical/warning burden increases."""
    d = df_exclude_vibration(scope_df)
    if d.empty:
        return 100.0
    crit = int((d["alert_level"] == "Critical").sum())
    warn = int((d["alert_level"] == "Warning").sum())
    penalty = (crit * 15) + (warn * 4)
    return max(0.0, min(100.0, 100.0 - penalty))


def engine_hours_proxy(scope_df: pd.DataFrame) -> float:
    """Hours covered by timestamps (proxy for analysed engine-hours)."""
    d = df_exclude_vibration(scope_df)
    if d.empty or "timestamp" not in d.columns:
        return 0.0
    ts = pd.to_datetime(d["timestamp"], errors="coerce").dropna()
    if ts.empty:
        return 0.0
    delta = (ts.max() - ts.min()).total_seconds() / 3600.0
    return max(delta, 0.0)


def t(key: str, **kwargs) -> str:
    """Translate a key using the language in session state (default: fr)."""
    lang = st.session_state.get(SS_LANG, "fr")
    if lang not in TRANSLATIONS:
        lang = "fr"
    text = TRANSLATIONS[lang].get(key, TRANSLATIONS["en"].get(key, key))
    if kwargs:
        return text.format(**kwargs)
    return text


def inject_custom_css() -> None:
    """Inject global styles: light corporate theme, KPI cards, pills, sidebar."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&display=swap');

            html, body, [class*="css"]  {{
                font-family: 'DM Sans', 'Segoe UI', system-ui, sans-serif;
            }}
            .stApp {{
                background: {COLOR_BG_PAGE};
                color: {COLOR_TEXT};
            }}
            .main .block-container {{
                padding-top: 1.25rem;
                padding-bottom: 2rem;
                max-width: 1400px;
            }}
            h1, h2, h3 {{
                color: {COLOR_PRIMARY_DARK} !important;
                font-weight: 600 !important;
            }}
            [data-testid="stSidebar"] {{
                background: {COLOR_WHITE};
                border-right: 1px solid #E2E8E4;
            }}
            [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] span {{
                color: {COLOR_TEXT} !important;
            }}
            [data-testid="stSidebar"] small, [data-testid="stSidebar"] .stCaption {{
                color: {COLOR_TEXT_MUTED} !important;
            }}
            /* Hide Streamlit default multipage list: navigation is top header only */
            [data-testid="stSidebarNav"] {{
                display: none !important;
            }}

            /* ----- Landing page: top nav (OCP-style) ----- */
            .landing-nav-links {{
                display: flex;
                align-items: center;
                justify-content: center;
                flex-wrap: wrap;
                gap: 0.35rem 1rem;
                padding-top: 0.5rem;
                font-size: 0.92rem;
                font-weight: 500;
                color: {COLOR_PRIMARY};
            }}
            .landing-nav-links .nav-link {{
                color: {COLOR_PRIMARY};
                opacity: 0.92;
                cursor: default;
            }}
            .landing-nav-links .nav-sep {{
                color: #C5D5CF;
                user-select: none;
            }}
            .top-nav-wrap {{
                background:#FFFFFF;
                padding:0.75rem 0 0.55rem;
                border-bottom:1px solid rgba(15,107,80,0.1);
                border-radius: 10px 10px 0 0;
            }}
            .top-nav-label {{
                text-align:center;
                font-size:0.86rem;
                color:{COLOR_PRIMARY_DARK};
                font-weight:600;
                margin-top:0.25rem;
                margin-bottom:-0.25rem;
            }}
            .nav-logo-fallback-oval {{
                width: 52px;
                height: 52px;
                background: linear-gradient(145deg, {COLOR_BRIGHT_GREEN}, {COLOR_PRIMARY});
                color: {COLOR_WHITE};
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: 800;
                font-size: 0.75rem;
                letter-spacing: 0.08em;
            }}
            /* ----- Full-width hero banner (industrial + green gradient) ----- */
            .landing-hero-left {{
                background: linear-gradient(
                    125deg,
                    {COLOR_BRIGHT_GREEN} 0%,
                    {COLOR_PRIMARY} 42%,
                    {COLOR_PRIMARY_DARK} 100%
                );
                padding: 2.5rem 2.25rem 2.75rem;
                border-radius: 0 0 0 22px;
                min-height: 400px;
                box-sizing: border-box;
                box-shadow: 0 20px 50px rgba(15, 107, 80, 0.22);
            }}
            .landing-hero-right {{
                background: linear-gradient(
                    160deg,
                    rgba(31, 166, 74, 0.2) 0%,
                    {COLOR_LIGHT_GREEN} 45%,
                    {COLOR_WHITE} 100%
                );
                padding: 1rem 1rem 1.5rem;
                border-radius: 0 0 22px 0;
                min-height: 400px;
                box-sizing: border-box;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: flex-end;
                position: relative;
                box-shadow: 0 16px 40px rgba(30, 42, 47, 0.08);
            }}
            .landing-hero-title {{
                font-size: clamp(1.35rem, 2.8vw, 2rem);
                font-weight: 700;
                color: rgba(255, 255, 255, 0.97);
                line-height: 1.25;
                margin: 0 0 1.75rem 0;
                letter-spacing: -0.02em;
                text-shadow: 0 2px 24px rgba(0, 0, 0, 0.12);
            }}
            .hero-stack-line {{
                margin: 0 0 0.15rem 0;
            }}
            .hero-stack-word {{
                font-size: clamp(2rem, 5vw, 3.35rem);
                font-weight: 800;
                line-height: 1.05;
                color: rgba(255, 255, 255, 0.88);
                letter-spacing: -0.03em;
                text-shadow: 0 2px 20px rgba(0, 0, 0, 0.15);
            }}
            .hero-stack-rule {{
                border: none;
                height: 1px;
                background: rgba(255, 255, 255, 0.35);
                margin: 0.55rem 0 0.65rem 0;
                max-width: 220px;
            }}
            .landing-hero-sub {{
                font-size: 1.02rem;
                line-height: 1.55;
                color: rgba(255, 255, 255, 0.9);
                margin: 1.5rem 0 0 0;
                max-width: 28rem;
            }}
            .hero-badges {{
                display: flex;
                flex-wrap: wrap;
                gap: 0.5rem;
                margin-top: 1.35rem;
            }}
            .hero-badge-pill {{
                display: inline-block;
                font-size: 0.72rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.06em;
                padding: 0.35rem 0.75rem;
                border-radius: 999px;
                background: rgba(255, 255, 255, 0.2);
                color: {COLOR_WHITE};
                border: 1px solid rgba(255, 255, 255, 0.35);
            }}
            .landing-loader-visual {{
                position: relative;
                width: 100%;
                max-width: 560px;
                margin: 0 auto;
            }}
            .landing-loader-visual img {{
                position: relative;
                z-index: 1;
            }}
            .decor-hotspot {{
                position: absolute;
                z-index: 2;
                width: 14px;
                height: 14px;
                border: 2px solid rgba(255, 255, 255, 0.85);
                border-radius: 50%;
                background: rgba(255, 255, 255, 0.25);
                box-shadow: 0 0 0 4px rgba(31, 166, 74, 0.15);
            }}
            .hero-loader-placeholder {{
                border: 2px dashed rgba(15, 107, 80, 0.35);
                border-radius: 16px;
                padding: 2rem 1.5rem;
                text-align: center;
                background: rgba(255, 255, 255, 0.65);
                max-width: 400px;
                margin: 0 auto 1rem;
            }}
            .hero-loader-placeholder h3 {{
                color: {COLOR_PRIMARY} !important;
                font-size: 1.1rem !important;
                margin: 0 0 0.5rem 0 !important;
            }}
            .hero-loader-placeholder p {{
                color: {COLOR_TEXT_MUTED} !important;
                font-size: 0.88rem !important;
                margin: 0 !important;
                line-height: 1.45 !important;
            }}
            .content-bridge {{
                height: 12px;
            }}

            /* Section titles */
            .ocp-section-title {{
                font-size: 1.15rem;
                font-weight: 600;
                color: {COLOR_PRIMARY_DARK};
                margin: 1.5rem 0 0.75rem 0;
                padding-bottom: 0.35rem;
                border-bottom: 2px solid {COLOR_LIGHT_GREEN};
            }}
            .ocp-section-kicker {{
                font-size: 0.75rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.12em;
                color: {COLOR_PRIMARY};
                margin: 0 0 0.35rem 0;
            }}

            /* Presentation-style insight header (slide) — sits below landing hero */
            .story-slide {{
                background: {COLOR_WHITE};
                border: 1px solid #D8E8E0;
                border-radius: 14px;
                padding: 2rem 2.25rem;
                margin: 2rem 0 1.5rem 0;
                box-shadow: 0 8px 32px rgba(15, 107, 80, 0.1);
                border-left: 6px solid {COLOR_PRIMARY};
            }}
            .story-slide-title {{
                font-size: clamp(1.5rem, 2.5vw, 2.1rem);
                font-weight: 700;
                color: {COLOR_PRIMARY_DARK};
                line-height: 1.2;
                margin: 0 0 0.75rem 0;
                letter-spacing: -0.02em;
            }}
            .story-slide-sub {{
                font-size: 1.05rem;
                color: {COLOR_TEXT_MUTED};
                line-height: 1.55;
                max-width: 52rem;
                margin: 0;
            }}

            /* Three insight boxes (executive narrative) */
            div[data-testid="stHorizontalBlock"]:has(.story-box) {{
                align-items: stretch !important;
            }}
            .story-box {{
                background: {COLOR_WHITE};
                border: 1px solid #E2E8E4;
                border-radius: 12px;
                padding: 1.25rem 1.35rem;
                height: 100%;
                min-height: 168px;
                box-sizing: border-box;
                box-shadow: 0 4px 16px rgba(31, 42, 46, 0.06);
                border-top: 3px solid {COLOR_PRIMARY};
                display: flex;
                flex-direction: column;
                gap: 0.5rem;
            }}
            .story-box-title {{
                font-size: 0.72rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.08em;
                color: {COLOR_PRIMARY};
                margin: 0;
            }}
            .story-box-lead {{
                font-size: 1.2rem;
                font-weight: 700;
                color: {COLOR_PRIMARY_DARK};
                line-height: 1.3;
                margin: 0;
            }}
            .story-box-detail {{
                font-size: 0.92rem;
                color: {COLOR_TEXT};
                line-height: 1.45;
                margin: 0;
                flex: 1;
            }}
            .story-box-causes {{
                font-size: 0.88rem;
                color: {COLOR_TEXT_MUTED};
                margin: 0.25rem 0 0 0;
                padding-left: 1.1rem;
            }}
            .story-box-causes li {{ margin-bottom: 0.25rem; }}

            .story-operational-gap {{
                margin: 2rem 0 0.5rem 0;
            }}

            /* KPI cards — equal height row */
            div[data-testid="stHorizontalBlock"]:has(.ocp-kpi-card) {{
                align-items: stretch !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.ocp-kpi-card) div[data-testid="column"] {{
                display: flex;
                flex-direction: column;
            }}
            div[data-testid="stHorizontalBlock"]:has(.ocp-kpi-card) div[data-testid="column"] > div {{
                flex: 1 1 auto;
                display: flex;
                flex-direction: column;
            }}
            div[data-testid="stHorizontalBlock"]:has(.ocp-kpi-card) div[data-testid="column"] div[data-testid="stMarkdownContainer"] {{
                flex: 1 1 auto;
                display: flex;
                flex-direction: column;
            }}
            .ocp-kpi-card {{
                background: {COLOR_WHITE};
                border: 1px solid #E2E8E4;
                border-radius: 12px;
                border-top: 4px solid {COLOR_PRIMARY};
                box-shadow: 0 2px 12px rgba(31, 42, 46, 0.06);
                padding: 1rem 1.1rem;
                height: 100%;
                min-height: 158px;
                max-height: 158px;
                box-sizing: border-box;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                overflow: hidden;
            }}
            .ocp-kpi-label {{
                font-size: 0.72rem;
                text-transform: uppercase;
                letter-spacing: 0.06em;
                color: {COLOR_TEXT_MUTED};
                line-height: 1.25;
                min-height: 2.5em;
            }}
            .ocp-kpi-value {{
                font-size: 1.85rem;
                font-weight: 700;
                color: {COLOR_PRIMARY_DARK};
                line-height: 1.1;
            }}
            .ocp-kpi-hint {{
                font-size: 0.78rem;
                color: {COLOR_ACCENT_GREEN};
                line-height: 1.25;
                min-height: 2.5em;
                display: flex;
                align-items: flex-end;
            }}

            /* Alert sidebar list */
            .ocp-alert-item {{
                background: {COLOR_WHITE};
                border: 1px solid #E2E8E4;
                border-radius: 10px;
                padding: 0.65rem 0.85rem;
                margin-bottom: 0.5rem;
                box-shadow: 0 1px 4px rgba(31, 42, 46, 0.04);
            }}
            .ocp-alert-item.critical {{ border-left: 4px solid {COLOR_CRITICAL}; }}
            .ocp-alert-item.warning {{ border-left: 4px solid {COLOR_WARNING}; }}
            .ocp-alert-item.normal {{ border-left: 4px solid {COLOR_ACCENT_GREEN}; }}
            .ocp-alert-title {{ font-weight: 600; font-size: 0.9rem; color: {COLOR_TEXT}; }}
            .ocp-alert-sub {{ font-size: 0.8rem; color: {COLOR_TEXT_MUTED}; }}

            /* Interpretation cards (presentation-style) */
            .ocp-interp-card {{
                background: {COLOR_WHITE};
                border: 1px solid #E2E8E4;
                border-radius: 12px;
                padding: 0;
                margin-bottom: 0.85rem;
                box-shadow: 0 4px 14px rgba(31, 42, 46, 0.06);
                overflow: hidden;
            }}
            .ocp-interp-card.warn {{ border-left: 4px solid {COLOR_WARNING}; }}
            .ocp-interp-card.crit {{ border-left: 4px solid {COLOR_CRITICAL}; }}
            .ocp-interp-levelbar {{
                font-size: 0.8rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                padding: 0.45rem 1rem;
                margin: 0;
            }}
            .ocp-interp-levelbar.warn {{ background: #FFF4E8; color: #B35C1E; }}
            .ocp-interp-levelbar.crit {{ background: #FDEAEA; color: {COLOR_CRITICAL}; }}
            .ocp-interp-inner {{ padding: 0.9rem 1.1rem 1.1rem; }}
            .ocp-interp-row {{
                font-size: 0.9rem;
                color: {COLOR_TEXT};
                margin: 0.35rem 0;
                line-height: 1.4;
            }}
            .ocp-interp-row strong {{
                color: {COLOR_TEXT_MUTED};
                font-weight: 600;
                min-width: 5.5rem;
                display: inline-block;
            }}
            .ocp-interp-detail {{
                font-size: 0.88rem;
                color: {COLOR_TEXT_MUTED};
                margin-top: 0.65rem;
                padding-top: 0.65rem;
                border-top: 1px solid #EEF2F0;
                line-height: 1.45;
            }}

            /* Level pills */
            .ocp-pill {{
                display: inline-block;
                font-size: 0.72rem;
                font-weight: 600;
                padding: 0.2rem 0.55rem;
                border-radius: 999px;
                text-transform: uppercase;
                letter-spacing: 0.04em;
            }}
            .ocp-pill.normal {{ background: {COLOR_LIGHT_GREEN}; color: {COLOR_PRIMARY_DARK}; }}
            .ocp-pill.warning {{ background: #FFF4E8; color: #B35C1E; }}
            .ocp-pill.critical {{ background: #FDEAEA; color: {COLOR_CRITICAL}; }}

            /* Table wrapper hint */
            .ocp-table-wrap {{
                border: 1px solid #E2E8E4;
                border-radius: 10px;
                overflow: hidden;
                background: {COLOR_WHITE};
            }}


            /* ----- MainVision / Lovable-inspired shell ----- */
            .main .block-container {{
                padding-top: 0.5rem;
                padding-bottom: 2rem;
                max-width: 1480px;
            }}
            .mv-header-shell {{
                background: linear-gradient(180deg, #FFFFFF 0%, #FAFBFA 100%);
                border: 1px solid #E3E8E5;
                border-radius: 14px;
                padding: 0.65rem 1rem 0.55rem;
                margin-bottom: 0.85rem;
                box-shadow: 0 8px 28px rgba(15, 107, 80, 0.06);
            }}
            .mv-brand-line {{
                display: flex;
                align-items: center;
                gap: 0.65rem;
            }}
            .mv-brand-text-title {{
                font-size: 1.15rem;
                font-weight: 700;
                color: #0A4F3C;
                letter-spacing: -0.02em;
                margin: 0;
                line-height: 1.15;
            }}
            .mv-brand-text-sub {{
                font-size: 0.78rem;
                color: #6B7280;
                margin: 0.1rem 0 0 0;
            }}
            .mv-nav-row [data-testid="stHorizontalBlock"] {{
                gap: 0.35rem;
            }}
            div[data-testid="stSidebar"] {{
                background: linear-gradient(180deg, #FFFFFF 0%, #EAF5F0 120%);
            }}
            .landing-hero-left {{
                background: linear-gradient(135deg, #FFFFFF 0%, #EEF1EE 55%, #EAF5F0 160%);
                border: 1px solid #D9E3DE;
                border-radius: 16px;
                padding: 1.75rem 1.6rem 1.85rem;
                min-height: 320px;
                box-sizing: border-box;
                box-shadow: 0 12px 36px rgba(30, 42, 47, 0.07);
            }}
            .landing-hero-title {{
                font-size: clamp(1.15rem, 2.2vw, 1.45rem);
                font-weight: 700;
                color: #0A4F3C;
                line-height: 1.3;
                margin: 0 0 0.75rem 0;
                letter-spacing: -0.02em;
            }}
            .landing-hero-sub {{
                font-size: 0.98rem;
                line-height: 1.55;
                color: #1E2A2F;
                margin: 0;
                max-width: 36rem;
            }}
            .mv-exec-kicker {{
                display: inline-block;
                font-size: 0.72rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.14em;
                color: #E87722;
                margin-bottom: 0.5rem;
            }}
            .hero-stack-line, .hero-stack-word, .hero-stack-rule {{
                display: none !important;
            }}
            .hero-badges {{
                margin-top: 1rem;
            }}
            .hero-badge-pill {{
                background: rgba(15, 107, 80, 0.08);
                color: #0A4F3C;
                border: 1px solid rgba(15, 107, 80, 0.18);
            }}
            .landing-hero-right {{
                background: linear-gradient(160deg, #FFF4EC 0%, #FFFFFF 55%, #EAF5F0 100%);
                border: 1px solid #E8E4DF;
                border-radius: 16px;
                min-height: 320px;
                box-sizing: border-box;
                padding: 0.85rem;
                box-shadow: 0 12px 32px rgba(232, 119, 34, 0.08);
            }}
            .mv-feature-grid {{
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 0.75rem;
                margin-top: 1rem;
            }}
            @media (max-width: 900px) {{
                .mv-feature-grid {{ grid-template-columns: 1fr; }}
            }}
            .mv-feature-card {{
                background: #FFFFFF;
                border: 1px solid #E2E8E4;
                border-radius: 12px;
                padding: 0.9rem 1rem;
                border-top: 3px solid #0F6B50;
                box-shadow: 0 2px 10px rgba(31, 42, 46, 0.05);
            }}
            .mv-feature-card:nth-child(2) {{ border-top-color: #E87722; }}
            .mv-feature-card:nth-child(3) {{ border-top-color: #2E8B57; }}
            .mv-feature-card h4 {{
                margin: 0 0 0.35rem 0;
                font-size: 0.95rem;
                color: #0A4F3C;
            }}
            .mv-feature-card p {{
                margin: 0;
                font-size: 0.86rem;
                color: #5E6A71;
                line-height: 1.45;
            }}
            .ocp-kpi-card {{
                border-top-width: 3px;
                min-height: 132px;
                max-height: none;
                border-radius: 14px;
            }}
            .ocp-kpi-card.mv-kpi-orange {{
                border-top-color: #E87722;
            }}
            .ocp-kpi-card.mv-kpi-green {{
                border-top-color: #0F6B50;
            }}
            /* Footer */
            .ocp-footer {{
                margin-top: 2.5rem;
                padding: 1.25rem 0;
                border-top: 1px solid #E2E8E4;
                font-size: 0.85rem;
                color: {COLOR_TEXT_MUTED};
                text-align: center;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _resolve_loader_image_path(assets_dir: Path) -> Path | None:
    """Prefer loader/chargeuse visuals under assets or public/assets."""
    parent = assets_dir.parent
    dirs = [assets_dir, parent / "public" / "assets", parent / "assets"]
    for d in dirs:
        if not d.is_dir():
            continue
        for name in ("chargeuse.png", "loader.png", "chargeuse.jpg", "loader.jpg"):
            p = d / name
            if p.is_file():
                return p
    return None


def render_top_header(project_root: Path, current_page: str) -> None:
    """
    MainVision header: logo, brand, horizontal navigation, language.
    """
    logo_path = resolve_brand_logo_path(project_root)
    nav_items = [
        ("accueil", "app.py", t("nav_home")),
        ("analyse", "pages/2_Analyse.py", t("nav_analytics")),
        ("alertes", "pages/3_Alertes.py", t("nav_alerts")),
        ("maintenance", "pages/4_Maintenance.py", t("nav_maintenance")),
        ("parametres", "pages/5_Parametres.py", t("nav_settings")),
    ]

    st.markdown('<div class="mv-header-shell">', unsafe_allow_html=True)
    r1c1, r1c2 = st.columns([1.15, 5.2])
    with r1c1:
        lc1, lc2 = st.columns([0.35, 0.65])
        with lc1:
            if logo_path is not None:
                st.image(str(logo_path), width=56)
            else:
                st.markdown('<div class="nav-logo-fallback-oval">OCP</div>', unsafe_allow_html=True)
        with lc2:
            st.markdown(
                f"""
                <div class="mv-brand-line">
                  <div>
                    <p class="mv-brand-text-title">OCP <span style="color:{COLOR_ORANGE};">MainVision</span></p>
                    <p class="mv-brand-text-sub">{html.escape(t("brand_tagline"))}</p>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with r1c2:
        st.markdown('<div class="mv-nav-row">', unsafe_allow_html=True)
        cnav = st.columns(len(nav_items))
        for col, (key, page_path, label) in zip(cnav, nav_items):
            with col:
                st.page_link(page_path, label=label, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    r2c1, r2c2 = st.columns([5.5, 1.0])
    with r2c2:
        lang_choice = st.selectbox(
            t("lang_switch_short"),
            options=["fr", "en"],
            format_func=lambda code: t("lang_fr") if code == "fr" else t("lang_en"),
            index=0 if st.session_state.get(SS_LANG, "fr") == "fr" else 1,
            key="header_lang_select_widget",
            label_visibility="collapsed",
        )
        st.session_state[SS_LANG] = lang_choice
    with r2c1:
        st.empty()

    st.markdown("</div>", unsafe_allow_html=True)


def render_landing_hero(project_root: Path) -> None:
    """MainVision hero: executive summary left, loader visual right."""
    assets_dir = project_root / "assets"
    loader_path = _resolve_loader_image_path(assets_dir)

    h_left, h_right = st.columns([1.05, 0.95], gap="medium")
    ek = html.escape(t("executive_summary_kicker"))
    body = html.escape(t("hero_exec_body"))
    b1 = html.escape(t("hero_badge_realtime"))
    b2 = html.escape(t("hero_badge_actionable"))

    with h_left:
        st.markdown(
            f"""
            <div class="landing-hero-left">
                <span class="mv-exec-kicker">{ek}</span>
                <p class="landing-hero-title">{html.escape(t("hero_land_title"))}</p>
                <p class="landing-hero-sub">{body}</p>
                <div class="hero-badges">
                    <span class="hero-badge-pill">{b1}</span>
                    <span class="hero-badge-pill">{b2}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with h_right:
        if loader_path is not None:
            mime = "image/png" if loader_path.suffix.lower() == ".png" else "image/jpeg"
            b64_loader = base64.b64encode(loader_path.read_bytes()).decode("utf-8")
            img_tag = (
                f'<img src="data:{mime};base64,{b64_loader}" alt="Chargeuse" '
                f'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;object-fit:contain;" />'
            )
            st.markdown(
                f"""
                <div class="landing-hero-right">
                    <div class="landing-loader-visual">
                        <span class="decor-hotspot" style="top:12%;left:14%;"></span>
                        <span class="decor-hotspot" style="top:20%;right:16%;"></span>
                        <span class="decor-hotspot" style="bottom:26%;left:22%;"></span>
                        {img_tag}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            ph_title = html.escape(t("hero_loader_placeholder_title"))
            ph_hint = html.escape(t("hero_loader_placeholder_hint"))
            st.markdown(
                f"""
                <div class="landing-hero-right">
                    <div class="hero-loader-placeholder">
                        <h3>{ph_title}</h3>
                        <p>{ph_hint}</p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown('<div class="content-bridge"></div>', unsafe_allow_html=True)


def render_mainvision_feature_cards() -> None:
    """Three compact value cards: Détecte / Priorise / Interprète."""
    c1 = html.escape(t("feature_card_detect_title"))
    d1 = html.escape(t("feature_card_detect_desc"))
    c2 = html.escape(t("feature_card_prior_title"))
    d2 = html.escape(t("feature_card_prior_desc"))
    c3 = html.escape(t("feature_card_interp_title"))
    d3 = html.escape(t("feature_card_interp_desc"))
    st.markdown(
        f"""
        <div class="mv-feature-grid">
          <div class="mv-feature-card"><h4>{c1}</h4><p>{d1}</p></div>
          <div class="mv-feature-card"><h4>{c2}</h4><p>{d2}</p></div>
          <div class="mv-feature-card"><h4>{c3}</h4><p>{d3}</p></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_accueil_kpi_mainvision(final_df: pd.DataFrame | None) -> None:
    """Home KPI row: Engine Health, critical, warnings, rows loaded."""
    if final_df is None or final_df.empty:
        cols = st.columns(4)
        placeholders = [
            t("kpi_engine_health_short"),
            t("kpi_critical"),
            t("kpi_warnings"),
            t("kpi_rows_loaded"),
        ]
        for col, lab in zip(cols, placeholders):
            with col:
                render_kpi_card(lab, t("placeholder_no_data_short"), t("landing_no_data_cta")[:60] + "…")
        return

    d = df_exclude_vibration(final_df)
    ehi = compute_engine_health_index(d)
    crit = int((d["alert_level"] == "Critical").sum())
    warn = int((d["alert_level"] == "Warning").sum())
    n = len(d)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="ocp-kpi-card mv-kpi-green"><div class="ocp-kpi-label">{html.escape(t("kpi_engine_health_short"))}</div>'
            f'<div class="ocp-kpi-value">{html.escape(f"{ehi:.0f}/100")}</div>'
            f'<div class="ocp-kpi-hint">{html.escape(t("section_engine_health"))}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        render_kpi_card(t("kpi_critical"), f"{crit:,}", t("kpi_hint_urgent"))
    with c3:
        st.markdown(
            f'<div class="ocp-kpi-card mv-kpi-orange"><div class="ocp-kpi-label">{html.escape(t("kpi_warnings"))}</div>'
            f'<div class="ocp-kpi-value">{html.escape(f"{warn:,}")}</div>'
            f'<div class="ocp-kpi-hint">{html.escape(t("kpi_hint_medium"))}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        render_kpi_card(t("kpi_rows_loaded"), f"{n:,}", t("kpi_hint_live"))


def render_kpi_card(label: str, value: str, hint: str) -> None:
    """Single KPI tile (OCP light card)."""
    st.markdown(
        f"""
        <div class="ocp-kpi-card">
            <div class="ocp-kpi-label">{html.escape(label)}</div>
            <div class="ocp-kpi-value">{html.escape(value)}</div>
            <div class="ocp-kpi-hint">{html.escape(hint)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def alert_item_class(level: str) -> str:
    lvl = str(level).lower()
    if lvl == "critical":
        return "critical"
    if lvl == "warning":
        return "warning"
    return "normal"


def level_pill_html(level: str) -> str:
    """Colored pill for alert level; label follows current language."""
    lvl = str(level).lower()
    cls = "normal" if lvl not in ("warning", "critical") else lvl
    label = t(f"level_{cls}")
    return f'<span class="ocp-pill {cls}">{html.escape(label)}</span>'


def compute_top_causes(df: pd.DataFrame, n: int = 3) -> list[str]:
    """Top N `possible_failure` values on warning/critical rows (Pareto-style insight)."""
    if df.empty or "possible_failure" not in df.columns:
        return []
    sub = df[df["alert_level"].isin(["Warning", "Critical"])]
    if sub.empty:
        return []
    s = sub["possible_failure"].dropna().astype(str).str.strip()
    s = s[s != ""]
    if s.empty:
        return []
    return s.value_counts().head(n).index.tolist()


def render_insight_slide() -> None:
    """Large presentation-style title band (data storytelling layer)."""
    title = html.escape(t("insight_slide_title"))
    subtitle = html.escape(t("insight_slide_subtitle"))
    st.markdown(
        f"""
        <div class="story-slide">
            <div class="story-slide-title">{title}</div>
            <p class="story-slide-sub">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight_boxes(scope_df: pd.DataFrame) -> None:
    """Three executive insight cards: volume, severity, Pareto causes."""
    anomalies = len(scope_df[scope_df["alert_level"].isin(["Warning", "Critical"])])
    records = len(scope_df)
    critical = int((scope_df["alert_level"] == "Critical").sum())
    causes = compute_top_causes(scope_df, 3)

    lead_vol = html.escape(t("insight_vol_lead", anomalies=f"{anomalies:,}"))
    detail_vol = html.escape(t("insight_vol_detail", records=f"{records:,}"))
    sev_body = html.escape(t("insight_sev_body", critical=critical))

    causes_html = ""
    if causes:
        items = "".join(f"<li>{html.escape(c)}</li>" for c in causes)
        causes_html = f'<ul class="story-box-causes">{items}</ul>'
    else:
        causes_html = f'<p class="story-box-detail">{html.escape(t("insight_pareto_none"))}</p>'

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""
            <div class="story-box">
                <p class="story-box-title">{html.escape(t("insight_vol_title"))}</p>
                <p class="story-box-lead">{lead_vol}</p>
                <p class="story-box-detail">{detail_vol}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="story-box">
                <p class="story-box-title">{html.escape(t("insight_sev_title"))}</p>
                <p class="story-box-detail">{sev_body}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="story-box">
                <p class="story-box-title">{html.escape(t("insight_pareto_title"))}</p>
                <p class="story-box-detail">{html.escape(t("insight_pareto_lead"))}</p>
                {causes_html}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_interpretation_block(row: pd.Series) -> None:
    """Interpretation card: level banner, sensor, time, cause, detail text."""
    lvl_raw = str(row.get("alert_level", "")).lower()
    is_crit = lvl_raw == "critical"
    emoji = "🔴" if is_crit else "⚠️"
    level_key = "interp_level_critical" if is_crit else "interp_level_warning"
    level_text = html.escape(t(level_key))
    bar_cls = "crit" if is_crit else "warn"
    card_cls = "crit" if is_crit else "warn"

    sensor = html.escape(str(row.get("sensor_name", "")))
    ts = html.escape(str(row.get("timestamp", "")))
    cause = html.escape(str(row.get("possible_failure", "") or "—"))
    msg = html.escape(str(row.get("interpretation_message", "")))

    st.markdown(
        f"""
        <div class="ocp-interp-card {card_cls}">
            <div class="ocp-interp-levelbar {bar_cls}">{emoji} {level_text}</div>
            <div class="ocp-interp-inner">
                <div class="ocp-interp-row"><strong>{html.escape(t("interp_label_sensor"))}:</strong> {sensor}</div>
                <div class="ocp-interp-row"><strong>{html.escape(t("interp_label_time"))}:</strong> {ts}</div>
                <div class="ocp-interp-row"><strong>{html.escape(t("interp_label_cause"))}:</strong> {cause}</div>
                <div class="ocp-interp-detail">{msg}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_alerts_dataframe(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    """Soft row backgrounds by alert_level (Normal / Warning / Critical)."""

    def row_style(row: pd.Series) -> list[str]:
        lvl = str(row.get("alert_level", ""))
        if lvl == "Critical":
            return [f"background-color: #FDEAEA; color: {COLOR_TEXT};"] * len(row)
        if lvl == "Warning":
            return [f"background-color: #FFF6ED; color: {COLOR_TEXT};"] * len(row)
        if lvl == "Normal":
            return [f"background-color: {COLOR_LIGHT_GREEN}; color: {COLOR_TEXT};"] * len(row)
        return [""] * len(row)

    return df.style.apply(row_style, axis=1)


# =============================================================================
# Excel discovery (Source des données page)
# =============================================================================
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
    """Heuristic auto-selection: thresholds / failure history / sensor values."""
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

    t_pick = pick_best(labeled, score_threshold)
    used = {t_pick} if t_pick else set()
    rest = [(p, low) for p, low in labeled if p not in used]
    f = pick_best(rest, score_failure)
    if f:
        used.add(f)
    rest2 = [(p, low) for p, low in labeled if p not in used]
    s_path = pick_best(rest2, score_sensor)
    return t_pick, f, s_path


def index_in_list(items: list[str], preferred: str | None) -> int:
    if preferred and preferred in items:
        return items.index(preferred)
    return 0


def render_sidebar_data_source(project_root: Path) -> None:
    """
    Shared sidebar configuration panel for data sources.
    This replaces the former dedicated "Source des données" page.
    """
    all_excel = discover_excel_files(project_root)
    auto_t, auto_f, auto_s = auto_pick_excel_paths(all_excel)

    st.sidebar.markdown(f"### {t('source_page_title')}")
    data_mode = st.sidebar.radio(
        t("data_mode_label"),
        options=(DATA_MODE_AUTO, DATA_MODE_UPLOAD),
        format_func=lambda m: t("mode_auto") if m == DATA_MODE_AUTO else t("mode_upload"),
        horizontal=True,
        key="source_page_data_mode",
    )

    thresholds_source = failure_source = sensor_source = None
    thr_label = fail_label = sens_label = ""

    if data_mode == DATA_MODE_AUTO:
        st.sidebar.caption(t("caption_auto"))
        if not all_excel:
            st.sidebar.warning(t("warn_no_excel"))

        st.sidebar.subheader(t("source_section_thresholds"))
        if all_excel:
            i_t = index_in_list(all_excel, auto_t)
            thresholds_source = st.sidebar.selectbox(
                t("file_thresholds"),
                options=all_excel,
                index=min(i_t, len(all_excel) - 1),
                format_func=lambda p: Path(p).name,
                key="source_auto_thresholds",
            )
            thr_label = Path(str(thresholds_source)).name

        st.sidebar.subheader(t("source_section_failure"))
        if all_excel:
            i_f = index_in_list(all_excel, auto_f)
            failure_source = st.sidebar.selectbox(
                t("file_failure"),
                options=all_excel,
                index=min(i_f, len(all_excel) - 1),
                format_func=lambda p: Path(p).name,
                key="source_auto_failure",
            )
            fail_label = Path(str(failure_source)).name

        st.sidebar.subheader(t("source_section_sensor"))
        if all_excel:
            i_s = index_in_list(all_excel, auto_s)
            sensor_source = st.sidebar.selectbox(
                t("file_sensor"),
                options=all_excel,
                index=min(i_s, len(all_excel) - 1),
                format_func=lambda p: Path(p).name,
                key="source_auto_sensor",
            )
            sens_label = Path(str(sensor_source)).name
    else:
        st.sidebar.caption(t("caption_upload"))
        st.sidebar.subheader(t("source_section_thresholds"))
        up_t = st.sidebar.file_uploader(t("file_thresholds"), type=["xlsx", "xls"], key="source_up_thresholds")
        if up_t:
            thresholds_source = up_t.getvalue()
            thr_label = up_t.name

        st.sidebar.subheader(t("source_section_failure"))
        up_f = st.sidebar.file_uploader(t("file_failure"), type=["xlsx", "xls"], key="source_up_failure")
        if up_f:
            failure_source = up_f.getvalue()
            fail_label = up_f.name

        st.sidebar.subheader(t("source_section_sensor"))
        up_s = st.sidebar.file_uploader(t("file_sensor"), type=["xlsx", "xls"], key="source_up_sensor")
        if up_s:
            sensor_source = up_s.getvalue()
            sens_label = up_s.name

    st.sidebar.divider()
    st.sidebar.markdown(f"**{t('source_selected_summary')}**")
    st.sidebar.write(f"• **{t('file_thresholds')}:** `{thr_label or '—'}`")
    st.sidebar.write(f"• **{t('file_failure')}:** `{fail_label or '—'}`")
    st.sidebar.write(f"• **{t('file_sensor')}:** `{sens_label or '—'}`")

    if st.session_state.get(SS_DATA_LOADED):
        st.sidebar.caption(
            f"✓ {t('source_selected_summary')}: "
            f"`{st.session_state.get(SS_THRESH_LABEL, '')}` | "
            f"`{st.session_state.get(SS_FAIL_LABEL, '')}` | "
            f"`{st.session_state.get(SS_SENS_LABEL, '')}`"
        )

    if st.sidebar.button(t("source_apply_btn"), type="primary", key="source_apply_button"):
        if not all([thresholds_source, failure_source, sensor_source]):
            st.sidebar.error(t("source_need_three"))
            return
        with st.spinner(t("loading_data")):
            try:
                final_df, threshold_table = load_pipeline(
                    thresholds_source,
                    failure_source,
                    sensor_source,
                )
            except Exception as exc:
                st.sidebar.error(t("msg_load_error", error=str(exc)))
                return

        st.session_state[SS_THRESH] = thresholds_source
        st.session_state[SS_FAIL] = failure_source
        st.session_state[SS_SENS] = sensor_source
        st.session_state[SS_THRESH_LABEL] = thr_label
        st.session_state[SS_FAIL_LABEL] = fail_label
        st.session_state[SS_SENS_LABEL] = sens_label
        st.session_state[SS_FINAL_DF] = final_df
        st.session_state[SS_THRESHOLD_TABLE] = threshold_table
        st.session_state[SS_DATA_LOADED] = True
        clear_filter_widget_keys()
        st.rerun()


def setup_page() -> Path:
    """Every page calls this first: session defaults + shared CSS."""
    if SS_LANG not in st.session_state:
        st.session_state[SS_LANG] = "fr"
    inject_custom_css()
    project_root = Path(__file__).parent.resolve()
    render_sidebar_data_source(project_root)
    return project_root


def get_loaded_data() -> tuple[pd.DataFrame, pd.DataFrame] | tuple[None, None]:
    """Return (final_df, threshold_table) if data was applied on Source page."""
    if not st.session_state.get(SS_DATA_LOADED):
        return None, None
    return st.session_state.get(SS_FINAL_DF), st.session_state.get(SS_THRESHOLD_TABLE)


def clear_filter_widget_keys() -> None:
    """Reset sidebar filters after a new dataset is loaded."""
    for k in ("sidebar_filter_dates", "sidebar_filter_sensors", "sidebar_filter_levels"):
        st.session_state.pop(k, None)


def apply_sidebar_filters(final_df: pd.DataFrame) -> pd.DataFrame:
    """Date / sensor / alert filters in the main area (sidebar = data sources only)."""
    base = df_exclude_vibration(final_df)
    if base.empty:
        st.warning(t("empty_filtered"))
        return base

    with st.expander(t("filters_panel_title"), expanded=False):
        st.caption(t("filters_panel_hint"))
        min_date = base["timestamp"].min().date()
        max_date = base["timestamp"].max().date()
        c1, c2, c3 = st.columns(3)
        with c1:
            st.date_input(
                t("date_range"),
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="sidebar_filter_dates",
            )
        sensor_options = sorted(base["sensor_name"].dropna().astype(str).unique().tolist())
        with c2:
            st.multiselect(
                t("sensor_name"),
                options=sensor_options,
                default=sensor_options[: min(8, len(sensor_options))] if sensor_options else [],
                key="sidebar_filter_sensors",
            )
        level_options = ["Normal", "Warning", "Critical"]
        with c3:
            st.multiselect(
                t("alert_level_filter"),
                options=level_options,
                default=["Warning", "Critical"],
                format_func=lambda x: t(f"level_{x.lower()}"),
                key="sidebar_filter_levels",
            )

    dr = st.session_state.get("sidebar_filter_dates")
    ss = st.session_state.get("sidebar_filter_sensors")
    lv = st.session_state.get("sidebar_filter_levels")

    filtered_df = base.copy()
    if isinstance(dr, tuple) and len(dr) == 2:
        start_date, end_date = dr
        filtered_df = filtered_df[
            (filtered_df["timestamp"].dt.date >= start_date)
            & (filtered_df["timestamp"].dt.date <= end_date)
        ]
    if ss:
        filtered_df = filtered_df[filtered_df["sensor_name"].isin(ss)]
    if lv:
        filtered_df = filtered_df[filtered_df["alert_level"].isin(lv)]
    return filtered_df


def render_trend_and_level_charts(filtered_df: pd.DataFrame) -> None:
    """Sensor trend + alert level donut chart (Analyse page)."""
    st.markdown(
        f'<div class="ocp-section-title" style="margin-top:1.75rem;">{html.escape(t("section_model"))}</div>',
        unsafe_allow_html=True,
    )
    if filtered_df.empty:
        st.warning(t("empty_filtered"))
        return

    chart_sensor = st.selectbox(
        t("chart_pick_sensor"),
        options=sorted(filtered_df["sensor_name"].astype(str).unique().tolist()),
        key="analyse_chart_sensor_pick",
    )
    chart_df = filtered_df[filtered_df["sensor_name"] == chart_sensor].copy().sort_values("timestamp")

    fig = px.line(
        chart_df,
        x="timestamp",
        y="value",
        title=t("chart_title_trend", sensor=chart_sensor),
        template="plotly_white",
    )
    fig.update_traces(line=dict(color=COLOR_PRIMARY, width=2))
    anomaly_points = chart_df[chart_df["alert_level"].isin(["Warning", "Critical"])].copy()
    if not anomaly_points.empty:
        colors = anomaly_points["alert_level"].map({"Warning": COLOR_WARNING, "Critical": COLOR_CRITICAL})
        fig.add_trace(
            go.Scatter(
                x=anomaly_points["timestamp"],
                y=anomaly_points["value"],
                mode="markers",
                name=t("trace_anomalies"),
                marker=dict(color=colors, size=9, symbol="circle", line=dict(width=0)),
                text=anomaly_points["alert_level"].map(lambda x: t(f"level_{str(x).lower()}")),
                hovertemplate="%{x}<br>%{y}<br>%{text}<extra></extra>",
            )
        )
    threshold_text = str(chart_df["threshold_used"].dropna().iloc[0]) if not chart_df.empty else ""
    min_value, max_value = _parse_threshold_bounds(threshold_text)
    if max_value is not None:
        fig.add_hline(
            y=max_value,
            line_dash="dash",
            line_color=COLOR_CRITICAL,
            annotation_text=t("threshold_max"),
        )
    if min_value is not None:
        fig.add_hline(
            y=min_value,
            line_dash="dash",
            line_color=COLOR_PRIMARY,
            annotation_text=t("threshold_min"),
        )
    # Annotate major anomalies (latest critical, then warning) for quick diagnosis.
    major = chart_df[chart_df["alert_level"].isin(["Critical", "Warning"])].copy()
    if not major.empty:
        major["sev_rank"] = major["alert_level"].map({"Critical": 2, "Warning": 1}).fillna(0)
        major = major.sort_values(["sev_rank", "timestamp"], ascending=[False, False]).head(2)
        for _, r in major.iterrows():
            fig.add_annotation(
                x=r["timestamp"],
                y=r["value"],
                text=t(f"level_{str(r['alert_level']).lower()}"),
                showarrow=True,
                arrowhead=2,
                ax=0,
                ay=-35,
                font=dict(color=COLOR_TEXT, size=11),
                bgcolor=COLOR_WHITE,
                bordercolor=COLOR_LIGHT_GREEN,
            )
    fig.update_layout(
        paper_bgcolor=COLOR_BG_PAGE,
        plot_bgcolor=COLOR_WHITE,
        font=dict(color=COLOR_TEXT, family="DM Sans, sans-serif"),
        margin=dict(l=48, r=24, t=56, b=48),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=True, gridcolor="#E8EEEB"),
        yaxis=dict(showgrid=True, gridcolor="#E8EEEB"),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_levels_chart"))}</div>',
        unsafe_allow_html=True,
    )
    level_counts = filtered_df["alert_level"].value_counts().reset_index()
    level_counts.columns = ["alert_level", "count"]
    level_counts["level_label"] = level_counts["alert_level"].map(lambda x: t(f"level_{str(x).lower()}"))
    fig_donut = px.pie(
        level_counts,
        names="level_label",
        values="count",
        color="alert_level",
        hole=0.58,
        color_discrete_map={
            "Normal": COLOR_ACCENT_GREEN,
            "Warning": COLOR_WARNING,
            "Critical": COLOR_CRITICAL,
        },
        template="plotly_white",
    )
    fig_donut.update_traces(
        textposition="inside",
        texttemplate="%{percent:.1%}<br>(%{value})",
        hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
        marker=dict(line=dict(color=COLOR_WHITE, width=2)),
    )
    fig_donut.update_layout(
        paper_bgcolor=COLOR_BG_PAGE,
        plot_bgcolor=COLOR_WHITE,
        font=dict(color=COLOR_TEXT),
        margin=dict(l=48, r=24, t=40, b=48),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_donut, use_container_width=True)


def render_recent_alert_cards(filtered_df: pd.DataFrame, n: int = 5) -> None:
    """Compact recent alert list (Alertes page)."""
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("panel_recent_alerts"))}</div>',
        unsafe_allow_html=True,
    )
    recent_alerts = (
        filtered_df[filtered_df["alert_level"].isin(["Warning", "Critical"])]
        .sort_values("timestamp", ascending=False)
        .head(n)
    )
    if recent_alerts.empty:
        st.markdown(
            f'<div class="ocp-alert-item normal"><span class="ocp-alert-sub">{html.escape(t("no_recent_alerts"))}</span></div>',
            unsafe_allow_html=True,
        )
        return
    for _, row in recent_alerts.iterrows():
        ac = alert_item_class(row["alert_level"])
        lvl_label = t(f"level_{str(row['alert_level']).lower()}")
        st.markdown(
            f"""
            <div class="ocp-alert-item {ac}">
                <div class="ocp-alert-title">{html.escape(str(row['sensor_name']))}</div>
                <div class="ocp-alert-sub">{html.escape(lvl_label)}</div>
                <div class="ocp-alert-sub">{html.escape(str(row['timestamp']))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_alerts_table(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        f'<div class="ocp-section-title" style="margin-top:1.25rem;">{html.escape(t("section_table"))}</div>',
        unsafe_allow_html=True,
    )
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
    display_df = filtered_df[available_cols].copy()
    st.markdown('<div class="ocp-table-wrap">', unsafe_allow_html=True)
    try:
        st.dataframe(
            style_alerts_dataframe(display_df),
            use_container_width=True,
            height=340,
            hide_index=True,
        )
    except Exception:
        st.dataframe(display_df, use_container_width=True, height=340)
    st.markdown("</div>", unsafe_allow_html=True)


def render_interpretation_section(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        f'<div class="ocp-section-title" style="margin-top:1.5rem;">{html.escape(t("section_interpretation"))}</div>',
        unsafe_allow_html=True,
    )
    interpreted_only = filtered_df[filtered_df["alert_level"].isin(["Warning", "Critical"])].copy()
    if interpreted_only.empty:
        st.info(t("no_interpretations"))
        return
    show_n = st.slider(
        t("slider_interpret_n"),
        min_value=3,
        max_value=20,
        value=8,
        key="alertes_interp_slider",
    )
    for _, row in interpreted_only.head(show_n).iterrows():
        render_interpretation_block(row)





def render_trend_line_only(filtered_df: pd.DataFrame) -> None:
    """Sensor time series + thresholds + anomaly markers (no distribution donut)."""
    st.markdown(
        f'<div class="ocp-section-title" style="margin-top:0.35rem;">{html.escape(t("section_model"))}</div>',
        unsafe_allow_html=True,
    )
    d = df_exclude_vibration(filtered_df)
    if d.empty:
        st.warning(t("empty_filtered"))
        return

    chart_sensor = st.selectbox(
        t("chart_pick_sensor"),
        options=sorted(d["sensor_name"].astype(str).unique().tolist()),
        key="analyse_chart_sensor_pick_lineonly",
    )
    chart_df = d[d["sensor_name"] == chart_sensor].copy().sort_values("timestamp")

    fig = px.line(
        chart_df,
        x="timestamp",
        y="value",
        title=t("chart_title_trend", sensor=chart_sensor),
        template="plotly_white",
    )
    fig.update_traces(line=dict(color=COLOR_PRIMARY, width=2))
    anomaly_points = chart_df[chart_df["alert_level"].isin(["Warning", "Critical"])].copy()
    if not anomaly_points.empty:
        colors = anomaly_points["alert_level"].map({"Warning": COLOR_WARNING, "Critical": COLOR_CRITICAL})
        fig.add_trace(
            go.Scatter(
                x=anomaly_points["timestamp"],
                y=anomaly_points["value"],
                mode="markers",
                name=t("trace_anomalies"),
                marker=dict(color=colors, size=9, symbol="circle", line=dict(width=0)),
                text=anomaly_points["alert_level"].map(lambda x: t(f"level_{str(x).lower()}")),
                hovertemplate="%{x}<br>%{y}<br>%{text}<extra></extra>",
            )
        )
    threshold_text = str(chart_df["threshold_used"].dropna().iloc[0]) if not chart_df.empty else ""
    min_value, max_value = _parse_threshold_bounds(threshold_text)
    if max_value is not None:
        fig.add_hline(
            y=max_value,
            line_dash="dash",
            line_color=COLOR_CRITICAL,
            annotation_text=t("threshold_max"),
        )
    if min_value is not None:
        fig.add_hline(
            y=min_value,
            line_dash="dash",
            line_color=COLOR_PRIMARY,
            annotation_text=t("threshold_min"),
        )
    major = chart_df[chart_df["alert_level"].isin(["Critical", "Warning"])].copy()
    if not major.empty:
        major["sev_rank"] = major["alert_level"].map({"Critical": 2, "Warning": 1}).fillna(0)
        major = major.sort_values(["sev_rank", "timestamp"], ascending=[False, False]).head(2)
        for _, r in major.iterrows():
            fig.add_annotation(
                x=r["timestamp"],
                y=r["value"],
                text=t(f"level_{str(r['alert_level']).lower()}"),
                showarrow=True,
                arrowhead=2,
                ax=0,
                ay=-35,
                font=dict(color=COLOR_TEXT, size=11),
                bgcolor=COLOR_WHITE,
                bordercolor=COLOR_LIGHT_GREEN,
            )
    fig.update_layout(
        paper_bgcolor=COLOR_BG_PAGE,
        plot_bgcolor=COLOR_WHITE,
        font=dict(color=COLOR_TEXT, family="DM Sans, sans-serif"),
        margin=dict(l=48, r=24, t=56, b=48),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=True, gridcolor="#E8EEEB"),
        yaxis=dict(showgrid=True, gridcolor="#E8EEEB"),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_analyse_kpi_banner(scope_df: pd.DataFrame) -> None:
    """Wide KPI strip for the Analyse page."""
    st.markdown(
        f'<p class="ocp-section-kicker">{html.escape(t("analyse_kpi_banner"))}</p>',
        unsafe_allow_html=True,
    )
    d = df_exclude_vibration(scope_df)
    if d.empty:
        st.info(t("empty_filtered"))
        return

    vol = len(d)
    crit = int((d["alert_level"] == "Critical").sum())
    warn = int((d["alert_level"] == "Warning").sum())
    hrs = engine_hours_proxy(d)
    ehi = compute_engine_health_index(d)
    sensors = d["sensor_name"].nunique()
    measures = vol
    thr_table = st.session_state.get(SS_THRESHOLD_TABLE)
    n_params = int(len(thr_table)) if thr_table is not None and hasattr(thr_table, "__len__") else 0

    cols = st.columns(7)
    metrics = [
        (t("kpi_volume_analyzed"), f"{vol:,}", t("kpi_hint_period")),
        (t("kpi_critical"), f"{crit:,}", t("kpi_hint_urgent")),
        (t("kpi_warnings"), f"{warn:,}", t("kpi_hint_medium")),
        (t("kpi_hours_analyzed"), f"{hrs:,.1f} h", t("kpi_hint_live")),
        (t("kpi_engine_health_short"), f"{ehi:.0f}/100", t("section_engine_health")),
        (t("kpi_active_sensors"), f"{sensors:,}", t("kpi_hint_channels")),
        (t("kpi_measures_treated"), f"{measures:,}", t("kpi_hint_live")),
    ]
    for col, (lab, val, hint) in zip(cols, metrics):
        with col:
            render_kpi_card(lab, val, hint)

    st.caption(f"{t('kpi_active_params')}: **{n_params}**")


def render_analyse_structured_section(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_structured_analysis"))}</div>',
        unsafe_allow_html=True,
    )
    d = df_exclude_vibration(filtered_df)
    if d.empty:
        st.warning(t("empty_filtered"))
        return

    r1c1, r1c2 = st.columns([1.4, 1.0])

    aw = d[d["alert_level"].isin(["Warning", "Critical"])].copy()
    aw = aw.copy()
    aw["day"] = aw["timestamp"].dt.floor("D")
    daily = aw.groupby("day").size().reset_index(name="n")
    with r1c1:
        if daily.empty:
            st.info(t("no_recent_alerts"))
        else:
            fig = px.area(
                daily,
                x="day",
                y="n",
                title=t("chart_anomaly_trend"),
                template="plotly_white",
                color_discrete_sequence=[COLOR_PRIMARY],
            )
            fig.update_layout(
                paper_bgcolor=COLOR_BG_PAGE,
                plot_bgcolor=COLOR_WHITE,
                font=dict(color=COLOR_TEXT, family="DM Sans, sans-serif"),
                margin=dict(l=48, r=24, t=56, b=48),
            )
            st.plotly_chart(fig, use_container_width=True)

    with r1c2:
        sub = aw.copy()
        if sub.empty:
            st.info(t("no_recent_alerts"))
        else:
            vc = sub["alert_level"].value_counts().reset_index()
            vc.columns = ["alert_level", "count"]
            vc = vc[vc["alert_level"].isin(["Critical", "Warning"])]
            if vc.empty:
                st.info(t("no_recent_alerts"))
            else:
                vc["label"] = vc["alert_level"].map(lambda x: t(f"level_{str(x).lower()}"))
                fig_d = px.pie(
                    vc,
                    names="label",
                    values="count",
                    hole=0.55,
                    title=t("chart_severity_donut"),
                    color="alert_level",
                    color_discrete_map={"Critical": COLOR_CRITICAL, "Warning": COLOR_WARNING},
                    template="plotly_white",
                )
                fig_d.update_traces(
                    textposition="inside",
                    textinfo="percent+value",
                    marker=dict(line=dict(color=COLOR_WHITE, width=2)),
                )
                fig_d.update_layout(
                    paper_bgcolor=COLOR_BG_PAGE,
                    font=dict(color=COLOR_TEXT),
                    margin=dict(l=24, r=24, t=48, b=24),
                    showlegend=True,
                )
                st.plotly_chart(fig_d, use_container_width=True)

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        if aw.empty:
            st.info(t("no_recent_alerts"))
        else:
            top_s = (
                aw["sensor_name"].astype(str).value_counts().head(12).reset_index()
            )
            top_s.columns = ["sensor", "count"]
            fig_b = px.bar(
                top_s,
                x="count",
                y="sensor",
                orientation="h",
                title=t("bar_top_anomaly_sensors"),
                template="plotly_white",
                color_discrete_sequence=[COLOR_PRIMARY],
            )
            fig_b.update_layout(
                paper_bgcolor=COLOR_BG_PAGE,
                plot_bgcolor=COLOR_WHITE,
                yaxis=dict(categoryorder="total ascending"),
                margin=dict(l=120, r=24, t=48, b=48),
            )
            st.plotly_chart(fig_b, use_container_width=True)

    with r2c2:
        if aw.empty or "possible_failure" not in aw.columns:
            st.info(t("insight_pareto_none"))
        else:
            top_c = (
                aw["possible_failure"].dropna().astype(str).str.strip()
            )
            top_c = top_c[top_c != ""].value_counts().head(12).reset_index()
            top_c.columns = ["cause", "count"]
            fig_c = px.bar(
                top_c,
                x="count",
                y="cause",
                orientation="h",
                title=t("bar_top_causes"),
                template="plotly_white",
                color_discrete_sequence=[COLOR_ORANGE],
            )
            fig_c.update_layout(
                paper_bgcolor=COLOR_BG_PAGE,
                plot_bgcolor=COLOR_WHITE,
                yaxis=dict(categoryorder="total ascending"),
                margin=dict(l=160, r=24, t=48, b=48),
            )
            st.plotly_chart(fig_c, use_container_width=True)

    code_col = None
    for c in d.columns:
        if "code" in str(c).lower():
            code_col = c
            break
    st.markdown(
        f'<div class="ocp-section-kicker" style="margin-top:0.5rem;">{html.escape(t("table_top_codes"))}</div>',
        unsafe_allow_html=True,
    )
    if code_col is None:
        top_codes = (
            aw["sensor_name"].astype(str).value_counts().head(15).reset_index()
        )
        top_codes.columns = ["parametre_ou_capteur", "occurrences"]
    else:
        top_codes = (
            aw[code_col].astype(str).value_counts().head(15).reset_index()
        )
        top_codes.columns = ["code", "occurrences"]
    st.dataframe(top_codes, use_container_width=True, hide_index=True)


def render_telemetry_monitoring_section(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_telemetry_monitoring"))}</div>',
        unsafe_allow_html=True,
    )
    d = df_exclude_vibration(filtered_df)
    if d.empty:
        st.warning(t("empty_filtered"))
        return

    c1, c2, c3, c4, c5 = st.columns(5)
    total_m = len(d)
    thr_table = st.session_state.get(SS_THRESHOLD_TABLE)
    n_params = int(len(thr_table)) if thr_table is not None and hasattr(thr_table, "__len__") else 0
    machines = 1
    alerts_n = int(d["alert_level"].isin(["Warning", "Critical"]).sum())

    with c1:
        render_kpi_card(t("kpi_total_sensor_measures"), f"{total_m:,}", t("kpi_hint_live"))
    with c2:
        render_kpi_card(t("kpi_active_params"), f"{n_params:,}", t("section_model"))
    with c3:
        render_kpi_card(t("kpi_machines_tracked"), f"{machines}", t("kpi_hint_period"))
    with c4:
        render_kpi_card(t("kpi_alerts_detected"), f"{alerts_n:,}", t("sum_critical_alerts"))
    with c5:
        render_kpi_card(t("kpi_active_sensors"), f"{d['sensor_name'].nunique():,}", t("kpi_hint_channels"))

    pick = st.selectbox(
        t("telemetry_chart_title"),
        options=sorted(d["sensor_name"].astype(str).unique().tolist()),
        key="mv_telemetry_sensor_pick",
    )
    sub = d[d["sensor_name"] == pick].sort_values("timestamp")
    if sub.empty:
        st.warning(t("empty_filtered"))
        return
    fig = px.line(sub, x="timestamp", y="value", template="plotly_white", title=pick)
    fig.update_traces(line=dict(color=COLOR_PRIMARY, width=2))
    an = sub[sub["alert_level"].isin(["Warning", "Critical"])]
    if not an.empty:
        fig.add_trace(
            go.Scatter(
                x=an["timestamp"],
                y=an["value"],
                mode="markers",
                name=t("trace_anomalies"),
                marker=dict(
                    color=an["alert_level"].map({"Warning": COLOR_WARNING, "Critical": COLOR_CRITICAL}),
                    size=10,
                ),
            )
        )
    thr_txt = str(sub["threshold_used"].dropna().iloc[0]) if not sub.empty else ""
    lo, hi = _parse_threshold_bounds(thr_txt)
    if hi is not None:
        fig.add_hline(y=hi, line_dash="dash", line_color=COLOR_CRITICAL, annotation_text=t("threshold_max"))
    if lo is not None:
        fig.add_hline(y=lo, line_dash="dash", line_color=COLOR_PRIMARY, annotation_text=t("threshold_min"))
    fig.update_layout(
        paper_bgcolor=COLOR_BG_PAGE,
        plot_bgcolor=COLOR_WHITE,
        font=dict(color=COLOR_TEXT),
        margin=dict(l=48, r=24, t=56, b=48),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_sensor_graph_section(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_sensor_chart"))}</div>',
        unsafe_allow_html=True,
    )
    render_trend_line_only(filtered_df)


def render_business_interpretation_section(scope_df: pd.DataFrame, filtered_df: pd.DataFrame) -> None:
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_business_interpretation"))}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<p class="ocp-section-kicker">{html.escape(t("insight_vol_title"))}</p>',
        unsafe_allow_html=True,
    )
    render_insight_boxes(filtered_df if not filtered_df.empty else scope_df)
    st.markdown(
        f'<p class="ocp-section-kicker">{html.escape(t("insight_sev_title"))}</p>',
        unsafe_allow_html=True,
    )
    st.caption(t("insight_slide_subtitle"))
    st.markdown(
        f'<p class="ocp-section-kicker">{html.escape(t("pareto_failures"))}</p>',
        unsafe_allow_html=True,
    )
    render_maintenance_pareto(scope_df, top_n=12)
    st.markdown(
        f'<p class="ocp-section-kicker">{html.escape(t("temporal_understanding"))}</p>',
        unsafe_allow_html=True,
    )
    d = df_exclude_vibration(filtered_df if not filtered_df.empty else scope_df)
    if d.empty or "timestamp" not in d.columns:
        st.info(t("empty_filtered"))
        return
    aw = d[d["alert_level"].isin(["Warning", "Critical"])].copy()
    if aw.empty:
        st.info(t("no_interpretations"))
        return
    aw["hour"] = aw["timestamp"].dt.hour
    hv = aw.groupby("hour").size().reset_index(name="n")
    fig = px.bar(
        hv,
        x="hour",
        y="n",
        template="plotly_white",
        title=t("temporal_understanding"),
        color_discrete_sequence=[COLOR_ORANGE],
    )
    fig.update_layout(
        paper_bgcolor=COLOR_BG_PAGE,
        plot_bgcolor=COLOR_WHITE,
        font=dict(color=COLOR_TEXT),
        margin=dict(l=48, r=24, t=56, b=48),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_analyse_page_body(scope_df: pd.DataFrame, filtered_df: pd.DataFrame) -> None:
    render_analyse_kpi_banner(scope_df)
    render_analyse_structured_section(filtered_df)
    render_telemetry_monitoring_section(filtered_df)
    render_sensor_graph_section(filtered_df)
    render_business_interpretation_section(scope_df, filtered_df)
    render_alert_interpretation_actions(scope_df, max_items=6)
    render_maintenance_action_section(scope_df, max_items=8)


def render_footer_full() -> None:
    st.markdown(
        f"""
        <div class="ocp-footer">
            <div style="font-size:1.02rem;font-weight:600;color:{COLOR_PRIMARY_DARK};max-width:40rem;margin:0 auto 1rem;line-height:1.5;">
                {html.escape(t("storytelling_summary"))}
            </div>
            <div>{html.escape(t("footer_line1"))}</div>
            <div style="margin-top:0.35rem;">{html.escape(t("footer_line2"))}</div>
            <div style="margin-top:0.5rem;opacity:0.85;">{html.escape(t("run_hint"))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row_from_df(final_df: pd.DataFrame) -> None:
    """Five KPI cards from a full (unfiltered) dataframe."""
    col1, col2, col3, col4, col5 = st.columns(5)
    total_records = len(final_df)
    total_alerts = len(final_df[final_df["alert_level"].isin(["Warning", "Critical"])])
    warning_count = int((final_df["alert_level"] == "Warning").sum())
    critical_count = int((final_df["alert_level"] == "Critical").sum())
    sensors_monitored = final_df["sensor_name"].nunique()
    with col1:
        render_kpi_card(t("kpi_total_records"), f"{total_records:,}", t("kpi_hint_live"))
    with col2:
        render_kpi_card(t("kpi_total_alerts"), f"{total_alerts:,}", t("kpi_hint_period"))
    with col3:
        render_kpi_card(t("kpi_warnings"), f"{warning_count:,}", t("kpi_hint_medium"))
    with col4:
        render_kpi_card(t("kpi_critical"), f"{critical_count:,}", t("kpi_hint_urgent"))
    with col5:
        render_kpi_card(t("kpi_sensors"), f"{sensors_monitored:,}", t("kpi_hint_channels"))


def _recommended_action(level: str) -> str:
    lvl = str(level).lower()
    if lvl == "critical":
        return t("action_immediate")
    if lvl == "warning":
        return t("action_inspect")
    return t("action_monitor")


def _parse_threshold_bounds(threshold_text: str) -> tuple[float | None, float | None]:
    max_match = re.search(r"max=([0-9]+(?:\.[0-9]+)?)", threshold_text or "")
    min_match = re.search(r"min=([0-9]+(?:\.[0-9]+)?)", threshold_text or "")
    max_v = float(max_match.group(1)) if max_match else None
    min_v = float(min_match.group(1)) if min_match else None
    return min_v, max_v


def render_alert_summary_banner(scope_df: pd.DataFrame) -> None:
    """Strong top summary for critical/warning maintenance visibility."""
    st.markdown(f'<div class="ocp-section-title">{html.escape(t("section_alert_summary"))}</div>', unsafe_allow_html=True)
    active = scope_df[scope_df["alert_level"].isin(["Warning", "Critical"])].copy()
    critical_n = int((scope_df["alert_level"] == "Critical").sum())
    warning_n = int((scope_df["alert_level"] == "Warning").sum())
    recent = active.sort_values("timestamp", ascending=False).head(1)
    most_sensor = (
        active["sensor_name"].astype(str).value_counts().index[0]
        if not active.empty
        else "—"
    )
    recent_text = "—"
    if not recent.empty:
        r = recent.iloc[0]
        recent_text = f"{r.get('sensor_name', '—')} | {r.get('timestamp', '—')}"
    if critical_n > 0:
        st.markdown(
            f"""
            <div style="background:#FDEAEA;border:1px solid #F5B8B8;border-left:6px solid {COLOR_CRITICAL};
                        border-radius:12px;padding:0.85rem 1rem;margin-bottom:0.85rem;">
                <div style="font-weight:700;color:{COLOR_CRITICAL};">🔴 {html.escape(t("sum_critical_alerts"))}: {critical_n}</div>
                <div style="font-size:0.88rem;color:{COLOR_TEXT};margin-top:0.2rem;">
                    {html.escape(t("sum_most_affected_sensor"))}: {html.escape(str(most_sensor))} ·
                    {html.escape(t("sum_recent_anomaly"))}: {html.escape(str(recent_text))}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(t("sum_critical_alerts"), f"{critical_n:,}", t("kpi_hint_urgent"))
    with c2:
        render_kpi_card(t("sum_warning_alerts"), f"{warning_n:,}", t("kpi_hint_medium"))
    with c3:
        render_kpi_card(t("sum_recent_anomaly"), str(recent_text), t("kpi_hint_period"))
    with c4:
        render_kpi_card(t("sum_most_affected_sensor"), str(most_sensor), t("kpi_hint_channels"))


def render_advanced_maintenance_kpis(scope_df: pd.DataFrame) -> None:
    """Maintenance-oriented KPI set for decision-making."""
    crit = int((scope_df["alert_level"] == "Critical").sum())
    warn = int((scope_df["alert_level"] == "Warning").sum())
    total = len(scope_df)
    sensors_out = scope_df[scope_df["alert_level"].isin(["Warning", "Critical"])]["sensor_name"].nunique()
    related_failures = (
        scope_df[scope_df["alert_level"].isin(["Warning", "Critical"])]["possible_failure"]
        .dropna()
        .astype(str)
        .str.strip()
    )
    related_failures = related_failures[related_failures != ""].nunique()
    last_anomaly = (
        scope_df[scope_df["alert_level"].isin(["Warning", "Critical"])]
        .sort_values("timestamp", ascending=False)
        .head(1)
    )
    last_anomaly_text = "—"
    if not last_anomaly.empty:
        x = last_anomaly.iloc[0]
        last_anomaly_text = f"{x.get('sensor_name', '—')} ({x.get('alert_level', '—')})"

    # Simple health index proxy from current alert burden.
    penalty = (crit * 15) + (warn * 4)
    health_idx = max(0, 100 - penalty if total > 0 else 100)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card(t("kpi_engine_health_index"), f"{health_idx:.0f}/100", t("section_engine_health"))
    with c2:
        render_kpi_card(t("kpi_critical"), f"{crit:,}", t("kpi_hint_urgent"))
    with c3:
        render_kpi_card(t("kpi_sensors_out_threshold"), f"{sensors_out:,}", t("alert_level_filter"))
    with c4:
        render_kpi_card(t("kpi_related_failures"), f"{related_failures:,}", t("insight_pareto_title"))
    with c5:
        render_kpi_card(t("kpi_last_anomaly"), last_anomaly_text, t("kpi_hint_period"))


def _sensor_family(sensor_name: str) -> str:
    s = str(sensor_name).lower()
    if any(k in s for k in ("temp", "temperature", "coolant", "heat", "huile")):
        return "temp"
    if any(k in s for k in ("press", "pressure", "bar")):
        return "pressure"
    if any(k in s for k in ("level", "niveau", "tank", "reservoir")):
        return "level"
    if any(k in s for k in ("volt", "current", "amp", "battery", "elect")):
        return "electrical"
    return "other"


def render_engine_health_section(scope_df: pd.DataFrame) -> None:
    """Family view: temperature, pressure, level, electrical with status colors."""
    st.markdown(f'<div class="ocp-section-title">{html.escape(t("section_engine_health"))}</div>', unsafe_allow_html=True)
    if scope_df.empty:
        st.info(t("empty_filtered"))
        return

    latest = scope_df.sort_values("timestamp").groupby("sensor_name", as_index=False).tail(1).copy()
    latest["family"] = latest["sensor_name"].map(_sensor_family)
    family_map = [
        ("temp", t("eng_temp")),
        ("pressure", t("eng_pressure")),
        ("level", t("eng_level")),
        ("electrical", t("eng_electrical")),
    ]

    cols = st.columns(4)
    for col, (fam_code, fam_label) in zip(cols, family_map):
        with col:
            fam_df = latest[latest["family"] == fam_code].copy()
            if fam_df.empty:
                render_kpi_card(fam_label, "—", t("no_recent_alerts"))
                continue
            fam_df = fam_df.sort_values("timestamp", ascending=False)
            r = fam_df.iloc[0]
            lvl = str(r.get("alert_level", "Normal"))
            pill = level_pill_html(lvl)
            threshold = str(r.get("threshold_used", "—"))
            st.markdown(
                f"""
                <div class="ocp-kpi-card">
                    <div class="ocp-kpi-label">{html.escape(fam_label)}</div>
                    <div class="ocp-kpi-value">{html.escape(str(round(float(r.get("value", 0.0)), 2)))}</div>
                    <div class="ocp-kpi-hint">{html.escape(t("eng_threshold"))}: {html.escape(threshold)}</div>
                    <div style="margin-top:0.35rem;">{pill}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_alert_interpretation_actions(scope_df: pd.DataFrame, max_items: int = 8) -> None:
    """Maintenance-oriented anomaly interpretation with recommended action."""
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_alert_interpret_advanced"))}</div>',
        unsafe_allow_html=True,
    )
    active = scope_df[scope_df["alert_level"].isin(["Warning", "Critical"])].copy()
    if active.empty:
        st.info(t("no_active_alerts_action"))
        return
    active = active.sort_values("timestamp", ascending=False).head(max_items)
    for _, row in active.iterrows():
        lvl = str(row.get("alert_level", "Warning"))
        action = _recommended_action(lvl)
        threshold_text = str(row.get("threshold_used", "—"))
        st.markdown(
            f"""
            <div class="ocp-interp-card {'crit' if str(lvl).lower() == 'critical' else 'warn'}">
                <div class="ocp-interp-levelbar {'crit' if str(lvl).lower() == 'critical' else 'warn'}">
                    {html.escape(t("interp_recommended_action"))}: {html.escape(action)}
                </div>
                <div class="ocp-interp-inner">
                    <div class="ocp-interp-row"><strong>{html.escape(t("interp_label_sensor"))}:</strong> {html.escape(str(row.get("sensor_name", "—")))}</div>
                    <div class="ocp-interp-row"><strong>{html.escape(t("eng_current_value"))}:</strong> {html.escape(str(row.get("value", "—")))}</div>
                    <div class="ocp-interp-row"><strong>{html.escape(t("interp_threshold_exceeded"))}:</strong> {html.escape(threshold_text)}</div>
                    <div class="ocp-interp-row"><strong>{html.escape(t("alert_level_filter"))}:</strong> {html.escape(t(f"level_{str(lvl).lower()}"))}</div>
                    <div class="ocp-interp-row"><strong>{html.escape(t("interp_label_cause"))}:</strong> {html.escape(str(row.get("possible_failure", "—")))}</div>
                    <div class="ocp-interp-detail">{html.escape(str(row.get("interpretation_message", "—")))}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_maintenance_action_section(scope_df: pd.DataFrame, max_items: int = 10) -> None:
    """Dedicated action list: monitor / inspect / schedule / immediate."""
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("section_maintenance_actions"))}</div>',
        unsafe_allow_html=True,
    )
    active = scope_df[scope_df["alert_level"].isin(["Normal", "Warning", "Critical"])].copy()
    if active.empty:
        st.info(t("action_none"))
        return
    active = active.sort_values("timestamp", ascending=False).head(max_items)
    # Prioritize by action urgency
    rank = {
        t("action_immediate"): 4,
        t("action_schedule"): 3,
        t("action_inspect"): 2,
        t("action_monitor"): 1,
    }
    active["recommended_action"] = active["alert_level"].map(
        lambda lvl: _recommended_action(str(lvl))
    )
    active["priority"] = active["recommended_action"].map(rank).fillna(0)
    active = active.sort_values(["priority", "timestamp"], ascending=[False, False])
    for _, row in active.iterrows():
        action = str(row.get("recommended_action", t("action_monitor")))
        icon = "🔴" if action == t("action_immediate") else ("🟠" if action in (t("action_schedule"), t("action_inspect")) else "🟢")
        st.markdown(
            f"- {icon} **{html.escape(action)}** — {html.escape(t('action_reco_for'))} "
            f"`{html.escape(str(row.get('sensor_name', '—')) )}` ({html.escape(str(row.get('alert_level', '—')))})"
        )


def render_maintenance_pareto(final_df: pd.DataFrame, top_n: int = 15) -> None:
    """Bar + cumulative line for `possible_failure` on warning/critical rows."""
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("maint_pareto_title"))}</div>',
        unsafe_allow_html=True,
    )
    if final_df.empty or "possible_failure" not in final_df.columns:
        st.info(t("maint_pareto_empty"))
        return
    sub = final_df[final_df["alert_level"].isin(["Warning", "Critical"])]
    s = sub["possible_failure"].dropna().astype(str).str.strip()
    s = s[s != ""]
    if s.empty:
        st.info(t("maint_pareto_empty"))
        return
    counts = s.value_counts().head(top_n).reset_index()
    counts.columns = ["cause", "count"]
    total = counts["count"].sum()
    if total <= 0:
        st.info(t("maint_pareto_empty"))
        return
    counts["cum_pct"] = counts["count"].cumsum() / total * 100.0

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=counts["cause"],
            y=counts["count"],
            name="Count",
            marker_color=COLOR_PRIMARY,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=counts["cause"],
            y=counts["cum_pct"],
            name="Cumulative %",
            mode="lines+markers",
            line=dict(color=COLOR_WARNING, width=2),
        ),
        secondary_y=True,
    )
    fig.update_xaxes(tickangle=-35)
    fig.update_yaxes(title_text="", secondary_y=False)
    fig.update_yaxes(title_text="%", range=[0, 105], secondary_y=True)
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=COLOR_BG_PAGE,
        plot_bgcolor=COLOR_WHITE,
        font=dict(color=COLOR_TEXT),
        margin=dict(l=48, r=48, t=40, b=120),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=480,
    )
    st.plotly_chart(fig, use_container_width=True)


def render_maintenance_recommendations(final_df: pd.DataFrame) -> None:
    """Short bullet list from top causes + generic maintenance advice."""
    st.markdown(
        f'<div class="ocp-section-title">{html.escape(t("maint_reco_title"))}</div>',
        unsafe_allow_html=True,
    )
    causes = compute_top_causes(final_df, 5)
    st.markdown(f"<p style='color:{COLOR_TEXT};line-height:1.5;'>{html.escape(t('maint_reco_intro'))}</p>", unsafe_allow_html=True)
    if causes:
        ul = "".join(
            f"<li style='margin:0.35rem 0;color:{COLOR_TEXT};'>{html.escape(c)}</li>" for c in causes
        )
        st.markdown(f"<ul style='padding-left:1.2rem;'>{ul}</ul>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{COLOR_TEXT_MUTED};line-height:1.5;margin-top:0.75rem;'>{html.escape(t('maint_reco_generic'))}</p>",
        unsafe_allow_html=True,
    )
