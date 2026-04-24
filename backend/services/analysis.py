from __future__ import annotations

import pandas as pd


def _severity_and_threshold(value: float, warning_t: float, critical_t: float, direction: str) -> tuple[str, float]:
    d = str(direction).lower()
    if d == "low":
        if value <= critical_t:
            return "CRITIQUE", critical_t
        if value <= warning_t:
            return "WARNING", warning_t
        return "NORMAL", warning_t
    if value >= critical_t:
        return "CRITIQUE", critical_t
    if value >= warning_t:
        return "WARNING", warning_t
    return "NORMAL", warning_t


def compute_alerts(sensor_df: pd.DataFrame, thresholds_df: pd.DataFrame) -> pd.DataFrame:
    # Vectorized implementation to avoid per-row Python loops.
    cols = ["temperature_huile", "pression_huile", "niveau_huile"]
    available = [c for c in cols if c in sensor_df.columns]
    if not available:
        return pd.DataFrame(columns=["timestamp", "sensor", "value", "threshold", "severity"])

    long_df = sensor_df[["timestamp", *available]].melt(
        id_vars=["timestamp"], var_name="sensor", value_name="value"
    )
    long_df["sensor"] = long_df["sensor"].astype(str).str.strip().str.lower()
    th = thresholds_df.copy()
    th["sensor"] = th["sensor"].astype(str).str.strip().str.lower()
    merged = long_df.merge(
        th[["sensor", "warning_threshold", "critical_threshold", "direction"]],
        on="sensor",
        how="inner",
    )
    if merged.empty:
        return pd.DataFrame(columns=["timestamp", "sensor", "value", "threshold", "severity"])

    def classify(row: pd.Series) -> tuple[str, float]:
        return _severity_and_threshold(
            float(row["value"]),
            float(row["warning_threshold"]),
            float(row["critical_threshold"]),
            str(row["direction"]),
        )

    sev = merged.apply(classify, axis=1)
    merged["severity"] = sev.apply(lambda x: x[0])
    merged["threshold"] = sev.apply(lambda x: float(x[1]))
    merged = merged[merged["severity"] != "NORMAL"].copy()
    return merged[["timestamp", "sensor", "value", "threshold", "severity"]].sort_values(
        "timestamp", ascending=False
    )


def engine_health_score(sensor_df: pd.DataFrame, thresholds_df: pd.DataFrame) -> dict:
    latest = sensor_df.sort_values("timestamp").iloc[-1]
    th = thresholds_df.copy()
    th["sensor"] = th["sensor"].astype(str).str.strip().str.lower()
    th = th.set_index("sensor")
    temp_warn = float(th.loc["temperature_huile", "warning_threshold"]) if "temperature_huile" in th.index else 80.0
    temp_dev = max(0.0, float(latest["temperature_huile"]) - temp_warn)
    pressure_instability = float(sensor_df["pression_huile"].tail(20).std() or 0.0)
    level_var = float(sensor_df["niveau_huile"].tail(20).std() or 0.0)
    engine_hours_factor = float(latest["engine_hours"]) / 10000.0
    score = 100.0 - (1.5 * temp_dev + 8.0 * pressure_instability + 12.0 * level_var + 20.0 * engine_hours_factor)
    score = max(0.0, min(100.0, score))
    if score < 40:
        status = "CRITICAL"
    elif score < 70:
        status = "WARNING"
    else:
        status = "NORMAL"
    return {"score": round(score, 1), "status": status}


def action_for_alert(sensor: str, severity: str) -> str:
    if severity == "CRITIQUE":
        if "temperature" in sensor:
            return "Intervention immédiate: vérifier refroidissement"
        if "pression" in sensor:
            return "Intervention immédiate: vérifier pompe à huile"
    if severity == "WARNING":
        return "Inspecter et planifier maintenance"
    return "Monitor"

