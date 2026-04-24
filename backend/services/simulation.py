from __future__ import annotations

from datetime import datetime, timedelta
import random

import pandas as pd


def inject_stream_step(sensor_df: pd.DataFrame) -> pd.DataFrame:
    last = sensor_df.sort_values("timestamp").iloc[-1]
    ts = pd.to_datetime(last["timestamp"]) + timedelta(seconds=2)
    temp = float(last["temperature_huile"]) + random.uniform(-0.8, 1.2)
    pressure = float(last["pression_huile"]) + random.uniform(-0.15, 0.15)
    level = float(last["niveau_huile"]) + random.uniform(-0.05, 0.05)
    hours = float(last["engine_hours"]) + (2.0 / 3600.0)
    if random.random() < 0.08:
        temp += random.uniform(8.0, 16.0)
    if random.random() < 0.06:
        pressure -= random.uniform(1.2, 2.0)
    row = pd.DataFrame(
        [
            {
                "timestamp": ts,
                "temperature_huile": temp,
                "pression_huile": max(0.1, pressure),
                "niveau_huile": max(0.1, level),
                "engine_hours": hours,
            }
        ]
    )
    return pd.concat([sensor_df, row], ignore_index=True).tail(500)

