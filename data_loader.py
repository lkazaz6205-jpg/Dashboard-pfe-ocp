"""
Data pipeline: Excel → preprocessing → anomaly detection → interpretation.
Used by the Source des données page and stored in st.session_state for all pages.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, BinaryIO

import pandas as pd

import anomaly_detection as ad
import interpretation as interp
import preprocessing as prep


def _as_excel_source(src: Any) -> str | BinaryIO:
    """Accept a filesystem path or raw bytes (from session after upload)."""
    if isinstance(src, bytes):
        return io.BytesIO(src)
    return src


def load_pipeline(thresholds_source: Any, failure_source: Any, sensor_source: Any) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Run the full pipeline. Each source may be:
    - str / Path to a local .xlsx file
    - io.BytesIO or bytes (uploaded file content stored in session)
    """
    thresholds_raw = prep.load_thresholds(_as_excel_source(thresholds_source))
    failure_raw = prep.load_failure_history(_as_excel_source(failure_source))
    sensor_raw = prep.load_sensor_data(_as_excel_source(sensor_source))

    thresholds_clean = prep.preprocess_dataset(thresholds_raw, is_sensor=False)
    failure_clean = prep.preprocess_dataset(failure_raw, is_sensor=False)
    sensor_clean = prep.preprocess_dataset(sensor_raw, is_sensor=True)

    alerts_df = ad.detect_anomalies(sensor_clean, thresholds_clean)
    final_df = interp.add_failure_interpretation(alerts_df, failure_clean)

    final_df["timestamp"] = pd.to_datetime(final_df["timestamp"], errors="coerce")
    final_df = final_df.dropna(subset=["timestamp"])

    threshold_table = ad.build_threshold_table(thresholds_clean).reset_index(drop=True)
    return final_df, threshold_table
