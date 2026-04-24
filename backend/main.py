from __future__ import annotations

from pathlib import Path
from typing import Any
import logging
import asyncio
import hashlib
import time

import pandas as pd
import numpy as np
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from services.analysis import action_for_alert, compute_alerts, engine_health_score
from services.notifications import maybe_notify_critical_alerts
from services.parser import load_failure_history, load_sensor_values, load_thresholds
from services.simulation import inject_stream_step

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample-data"
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="OCP MainVision API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATE: dict[str, Any] = {
    "mode": "auto",
    "sensor_df": None,
    "threshold_df": None,
    "failure_df": None,
    "source_name": "sample-data/sensor_values.csv",
    "data_version": 0,
    "parse_cache": {},
    "computed_cache_version": -1,
    "computed_alerts": None,
    "computed_summary": None,
    "computed_engine_health": None,
}


def _ensure_loaded() -> None:
    if STATE["sensor_df"] is not None:
        return
    STATE["sensor_df"] = load_sensor_values(SAMPLE / "sensor_values.csv")
    STATE["threshold_df"] = load_thresholds(SAMPLE / "thresholds.csv")
    STATE["failure_df"] = load_failure_history(SAMPLE / "failure_history.csv")


def _build_payload() -> dict[str, Any]:
    sensor_df: pd.DataFrame = STATE["sensor_df"]
    thresholds_df: pd.DataFrame = STATE["threshold_df"]
    failure_df: pd.DataFrame = STATE["failure_df"]
    alerts = compute_alerts(sensor_df, thresholds_df)
    if not alerts.empty:
        alerts = alerts.sort_values("timestamp", ascending=False).copy()
        alerts["related_failure"] = alerts["sensor"].map(
            {
                "temperature_huile": "Cooling system issue",
                "pression_huile": "Oil pump degradation",
                "niveau_huile": "Oil leakage risk",
            }
        ).fillna("Unknown")
        alerts["action"] = alerts.apply(lambda r: action_for_alert(r["sensor"], r["severity"]), axis=1)
    else:
        alerts = pd.DataFrame(columns=["timestamp", "sensor", "value", "threshold", "severity", "related_failure", "action"])

    top_sensor = alerts["sensor"].value_counts().index[0] if not alerts.empty else "N/A"
    last_anomaly = alerts.iloc[0]["timestamp"] if not alerts.empty else None
    critical_count = int((alerts["severity"] == "CRITIQUE").sum())
    warning_count = int((alerts["severity"] == "WARNING").sum())

    return {
        "mode": STATE["mode"],
        "source_name": STATE["source_name"],
        "data_version": STATE["data_version"],
        "summary": {
            "critical_alerts": critical_count,
            "warning_alerts": warning_count,
            "last_anomaly": str(last_anomaly) if last_anomaly is not None else None,
            "most_affected_sensor": top_sensor,
        },
        "engine_health": engine_health_score(sensor_df, thresholds_df),
        "series": sensor_df.sort_values("timestamp").to_dict(orient="records"),
        "alerts": alerts.to_dict(orient="records"),
        "thresholds": thresholds_df.to_dict(orient="records"),
        "failure_history": failure_df.to_dict(orient="records"),
    }


def _content_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _cached_parse_bytes(
    cache_key_prefix: str,
    content: bytes,
    parse_fn,
) -> pd.DataFrame:
    key = f"{cache_key_prefix}:{_content_hash(content)}"
    cache: dict[str, pd.DataFrame] = STATE["parse_cache"]
    if key in cache:
        return cache[key].copy()
    parsed = parse_fn(content)
    cache[key] = parsed.copy()
    # Keep cache bounded.
    if len(cache) > 25:
        oldest_key = next(iter(cache.keys()))
        cache.pop(oldest_key, None)
    return parsed


def _ensure_computed_cache() -> None:
    if STATE["computed_cache_version"] == STATE["data_version"]:
        return
    sensor_df: pd.DataFrame = STATE["sensor_df"]
    thresholds_df: pd.DataFrame = STATE["threshold_df"]
    alerts = compute_alerts(sensor_df, thresholds_df)
    if not alerts.empty:
        alerts = alerts.sort_values("timestamp", ascending=False).copy()
        alerts["related_failure"] = alerts["sensor"].map(
            {
                "temperature_huile": "Cooling system issue",
                "pression_huile": "Oil pump degradation",
                "niveau_huile": "Oil leakage risk",
            }
        ).fillna("Unknown")
        alerts["action"] = alerts.apply(lambda r: action_for_alert(r["sensor"], r["severity"]), axis=1)
    else:
        alerts = pd.DataFrame(columns=["timestamp", "sensor", "value", "threshold", "severity", "related_failure", "action"])

    top_sensor = alerts["sensor"].value_counts().index[0] if not alerts.empty else "N/A"
    last_anomaly = alerts.iloc[0]["timestamp"] if not alerts.empty else None
    critical_count = int((alerts["severity"] == "CRITIQUE").sum())
    warning_count = int((alerts["severity"] == "WARNING").sum())
    summary = {
        "critical_alerts": critical_count,
        "warning_alerts": warning_count,
        "last_anomaly": str(last_anomaly) if last_anomaly is not None else None,
        "most_affected_sensor": top_sensor,
    }
    STATE["computed_alerts"] = alerts
    STATE["computed_summary"] = summary
    STATE["computed_engine_health"] = engine_health_score(sensor_df, thresholds_df)
    STATE["computed_cache_version"] = STATE["data_version"]


def _downsample_series(sensor_df: pd.DataFrame, max_points: int) -> pd.DataFrame:
    if len(sensor_df) <= max_points:
        return sensor_df
    step = int(np.ceil(len(sensor_df) / max_points))
    return sensor_df.iloc[::step].copy()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/dashboard")
def dashboard(
    max_points: int = 300,
    alerts_limit: int = 200,
):
    _ensure_loaded()
    if STATE["mode"] == "auto":
        STATE["sensor_df"] = inject_stream_step(STATE["sensor_df"])
        STATE["data_version"] += 1
    payload = _build_payload()
    # Email trigger is connected here: right after alerts generation in payload.
    # Non-blocking + dedup/cooldown logic lives in services/notifications.py.
    maybe_notify_critical_alerts(
        alerts_df=pd.DataFrame(payload.get("alerts", [])),
        source_name=STATE.get("source_name", "unknown"),
        state=STATE,
    )
    sensor_df = pd.DataFrame(payload["series"])
    if not sensor_df.empty:
        payload["series"] = _downsample_series(sensor_df, max_points=max_points).to_dict(orient="records")
    payload["alerts"] = payload["alerts"][: max(10, alerts_limit)]
    payload["meta"] = {
        "total_series_rows": len(STATE["sensor_df"]) if STATE["sensor_df"] is not None else 0,
        "returned_series_rows": len(payload["series"]),
        "alerts_returned": len(payload["alerts"]),
    }
    return payload


@app.get("/api/summary")
def summary():
    _ensure_loaded()
    _ensure_computed_cache()
    return {
        "mode": STATE["mode"],
        "source_name": STATE["source_name"],
        "data_version": STATE["data_version"],
        "summary": STATE["computed_summary"],
        "engine_health": STATE["computed_engine_health"],
    }


@app.get("/api/charts")
def charts(max_points: int = 240):
    _ensure_loaded()
    sensor_df: pd.DataFrame = STATE["sensor_df"].sort_values("timestamp")
    sampled = _downsample_series(sensor_df, max_points=max_points)
    return {
        "source_name": STATE["source_name"],
        "data_version": STATE["data_version"],
        "series": sampled.to_dict(orient="records"),
        "thresholds": STATE["threshold_df"].to_dict(orient="records"),
        "meta": {
            "total_series_rows": len(sensor_df),
            "returned_series_rows": len(sampled),
        },
    }


@app.get("/api/alerts")
def alerts(limit: int = 100, offset: int = 0):
    _ensure_loaded()
    _ensure_computed_cache()
    alerts_df: pd.DataFrame = STATE["computed_alerts"]
    total = len(alerts_df)
    start = max(0, offset)
    end = max(start, start + max(1, limit))
    page_df = alerts_df.iloc[start:end].copy()
    return {
        "source_name": STATE["source_name"],
        "data_version": STATE["data_version"],
        "total": total,
        "limit": limit,
        "offset": offset,
        "alerts": page_df.to_dict(orient="records"),
    }


@app.post("/api/upload")
async def upload_files(
    mode: str = "upload",
    sensor_values: UploadFile | None = File(default=None),
    failure_history: UploadFile | None = File(default=None),
    thresholds: UploadFile | None = File(default=None),
):
    _ensure_loaded()
    if mode == "auto":
        STATE["mode"] = "auto"
        STATE["source_name"] = "auto/simulated-stream"
        STATE["data_version"] += 1
        return {"ok": True, "message": "Mode automatique activé"}

    statuses = []
    t0 = time.perf_counter()
    if sensor_values:
        try:
            raw = await sensor_values.read()
            STATE["sensor_df"] = await asyncio.to_thread(
                _cached_parse_bytes,
                "sensor",
                raw,
                load_sensor_values,
            )
            STATE["source_name"] = sensor_values.filename or "uploaded sensor file"
            STATE["data_version"] += 1
            statuses.append({"name": sensor_values.filename, "loaded": True, "message": "chargé"})
        except Exception as exc:
            statuses.append({"name": sensor_values.filename, "loaded": False, "message": str(exc)})
    if failure_history:
        try:
            raw = await failure_history.read()
            STATE["failure_df"] = await asyncio.to_thread(
                _cached_parse_bytes,
                "failure",
                raw,
                load_failure_history,
            )
            STATE["data_version"] += 1
            statuses.append({"name": failure_history.filename, "loaded": True, "message": "chargé"})
        except Exception as exc:
            statuses.append({"name": failure_history.filename, "loaded": False, "message": str(exc)})
    if thresholds:
        try:
            raw = await thresholds.read()
            STATE["threshold_df"] = await asyncio.to_thread(
                _cached_parse_bytes,
                "thresholds",
                raw,
                load_thresholds,
            )
            STATE["data_version"] += 1
            statuses.append({"name": thresholds.filename, "loaded": True, "message": "chargé"})
        except Exception as exc:
            statuses.append({"name": thresholds.filename, "loaded": False, "message": str(exc)})
    STATE["mode"] = "upload"
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    return {"ok": True, "files": statuses, "parse_ms": elapsed_ms, "data_version": STATE["data_version"]}

