from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import pandas as pd

REQUIRED_SENSOR_COLUMNS = {
    "timestamp",
    "temperature_huile",
    "pression_huile",
    "niveau_huile",
    "engine_hours",
}


def _read_dataframe(src: str | Path | bytes | BinaryIO) -> pd.DataFrame:
    if isinstance(src, (str, Path)):
        p = Path(src)
        if p.suffix.lower() == ".csv":
            return pd.read_csv(p)
        return pd.read_excel(p)
    if isinstance(src, bytes):
        b = BytesIO(src)
        try:
            return pd.read_csv(b)
        except Exception:
            b.seek(0)
            return pd.read_excel(b)
    try:
        return pd.read_csv(src)
    except Exception:
        src.seek(0)
        return pd.read_excel(src)


def load_sensor_values(src: str | Path | bytes | BinaryIO) -> pd.DataFrame:
    df = _read_dataframe(src)
    df.columns = [str(c).strip() for c in df.columns]
    missing = REQUIRED_SENSOR_COLUMNS - set(df.columns)
    if missing:
        cols = ", ".join(sorted(missing))
        raise ValueError(f"fichier invalide: colonnes manquantes -> {cols}")
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    out = out.dropna(subset=["timestamp"]).sort_values("timestamp")
    for c in ["temperature_huile", "pression_huile", "niveau_huile", "engine_hours"]:
        out[c] = pd.to_numeric(out[c], errors="coerce")
    return out.dropna(subset=["temperature_huile", "pression_huile", "niveau_huile"])


def load_thresholds(src: str | Path | bytes | BinaryIO) -> pd.DataFrame:
    df = _read_dataframe(src)
    df.columns = [str(c).strip() for c in df.columns]
    required = {"sensor", "warning_threshold", "critical_threshold"}
    missing = required - set(df.columns)
    if missing:
        cols = ", ".join(sorted(missing))
        raise ValueError(f"fichier invalide: colonnes manquantes -> {cols}")
    out = df.copy()
    out["sensor"] = out["sensor"].astype(str).str.strip().str.lower()
    out["warning_threshold"] = pd.to_numeric(out["warning_threshold"], errors="coerce")
    out["critical_threshold"] = pd.to_numeric(out["critical_threshold"], errors="coerce")
    # Optional threshold direction from file ("high" or "low").
    if "direction" in out.columns:
        out["direction"] = out["direction"].astype(str).str.strip().str.lower()
    else:
        out["direction"] = out["sensor"].map(
            lambda s: "low" if ("pression" in s or "pressure" in s) else "high"
        )
    out = out.dropna(subset=["warning_threshold", "critical_threshold"])
    return out


def load_failure_history(src: str | Path | bytes | BinaryIO) -> pd.DataFrame:
    df = _read_dataframe(src)
    df.columns = [str(c).strip() for c in df.columns]
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df

