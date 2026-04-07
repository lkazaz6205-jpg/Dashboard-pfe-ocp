from pathlib import Path
import re
import unicodedata

import numpy as np
import pandas as pd

import preprocessing as prep


# -----------------------------
# Helpers
# -----------------------------
def normalize_text(text: str) -> str:
    """
    Make text easier to compare:
    - lowercase
    - remove accents
    - keep only letters/numbers/underscore
    """
    text = str(text).lower().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace(" ", "_")
    text = re.sub(r"[^a-z0-9_]", "", text)
    text = re.sub(r"_+", "_", text)
    return text


def parse_threshold_value(raw_threshold: str) -> tuple[float | None, float | None, str]:
    """
    Parse threshold text and return:
    (min_threshold, max_threshold, threshold_used_text)

    Supported simple cases:
    - max only: "70", "<=70", "<70"
    - min only: ">=10", ">10"
    - range: "10-70", "10 to 70"
    """
    s = str(raw_threshold).strip().lower()
    s = s.replace(",", ".")

    numbers = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]

    # Case 1: range format
    if ("-" in s or "to" in s or "entre" in s) and len(numbers) >= 2:
        min_t = min(numbers[0], numbers[1])
        max_t = max(numbers[0], numbers[1])
        return min_t, max_t, f"min={min_t}, max={max_t}"

    # Case 2: explicit operators
    if ">=" in s or ">" in s:
        if numbers:
            min_t = numbers[0]
            return min_t, None, f"min={min_t}"
    if "<=" in s or "<" in s:
        if numbers:
            max_t = numbers[0]
            return None, max_t, f"max={max_t}"

    # Case 3: single number (default to max threshold)
    if len(numbers) == 1:
        max_t = numbers[0]
        return None, max_t, f"max={max_t}"

    return None, None, "no_threshold"


def build_threshold_table(thresholds_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a simple threshold table:
    [sensor_name_ref, sensor_name_norm, min_threshold, max_threshold, threshold_used]
    """
    df = thresholds_df.copy()

    # Find likely parameter and threshold columns.
    param_col = next((c for c in df.columns if "param" in c), None)
    seuil_col = next((c for c in df.columns if "seuil" in c), None)

    if param_col is None or seuil_col is None:
        raise ValueError("Could not find parameter/threshold columns in thresholds file.")

    table = df[[param_col, seuil_col]].copy()
    table.columns = ["sensor_name_ref", "raw_threshold"]

    table["sensor_name_norm"] = table["sensor_name_ref"].apply(normalize_text)
    parsed = table["raw_threshold"].apply(parse_threshold_value)
    table["min_threshold"] = parsed.apply(lambda x: x[0])
    table["max_threshold"] = parsed.apply(lambda x: x[1])
    table["threshold_used"] = parsed.apply(lambda x: x[2])

    # Remove rows where both thresholds are missing
    table = table[~(table["min_threshold"].isna() & table["max_threshold"].isna())].copy()
    table = table.drop_duplicates(subset=["sensor_name_norm", "threshold_used"])

    return table.reset_index(drop=True)


def best_threshold_match(sensor_name: str, threshold_table: pd.DataFrame) -> pd.Series | None:
    """
    Match one sensor name with closest threshold rule using simple text overlap.
    """
    sensor_norm = normalize_text(sensor_name)
    sensor_tokens = set(t for t in sensor_norm.split("_") if t)

    best_idx = None
    best_score = 0

    for idx, row in threshold_table.iterrows():
        ref_norm = row["sensor_name_norm"]
        ref_tokens = set(t for t in ref_norm.split("_") if t)

        # Exact/contains gets strong score
        if sensor_norm == ref_norm or sensor_norm in ref_norm or ref_norm in sensor_norm:
            score = 100
        else:
            # Token overlap score
            score = len(sensor_tokens.intersection(ref_tokens))

        if score > best_score:
            best_score = score
            best_idx = idx

    if best_idx is None or best_score == 0:
        return None
    return threshold_table.loc[best_idx]


def classify_alert(value: float, min_t: float | None, max_t: float | None) -> str:
    """
    Rule-based 3-level classification:
    - Normal
    - Warning (slightly outside threshold, <= 10%)
    - Critical (clearly outside threshold, > 10%)
    """
    if pd.isna(value):
        return "Normal"

    # Case: range [min, max]
    if min_t is not None and max_t is not None:
        if min_t <= value <= max_t:
            return "Normal"
        # Distance from nearest boundary
        if value < min_t:
            diff_ratio = (min_t - value) / (abs(min_t) if min_t != 0 else 1)
        else:
            diff_ratio = (value - max_t) / (abs(max_t) if max_t != 0 else 1)
        return "Warning" if diff_ratio <= 0.10 else "Critical"

    # Case: min only
    if min_t is not None:
        if value >= min_t:
            return "Normal"
        diff_ratio = (min_t - value) / (abs(min_t) if min_t != 0 else 1)
        return "Warning" if diff_ratio <= 0.10 else "Critical"

    # Case: max only
    if max_t is not None:
        if value <= max_t:
            return "Normal"
        diff_ratio = (value - max_t) / (abs(max_t) if max_t != 0 else 1)
        return "Warning" if diff_ratio <= 0.10 else "Critical"

    return "Normal"


def classify_alert_vectorized(
    values: np.ndarray,
    min_t: np.ndarray,
    max_t: np.ndarray,
) -> np.ndarray:
    """
    Vectorized equivalent of classify_alert for arrays.
    NaN in values -> Normal. Both min and max NaN -> Normal (caller handles no_match).
    """
    v = np.asarray(values, dtype=float)
    mn = np.asarray(min_t, dtype=float)
    mx = np.asarray(max_t, dtype=float)
    n = len(v)
    out = np.full(n, "Normal", dtype=object)

    bad_v = np.isnan(v)
    no_bounds = np.isnan(mn) & np.isnan(mx)
    mask_eval = ~bad_v & ~no_bounds

    # --- Range [min, max] ---
    rng = mask_eval & ~np.isnan(mn) & ~np.isnan(mx)
    in_rng = rng & (v >= mn) & (v <= mx)
    out[in_rng] = "Normal"

    below = rng & (v < mn)
    denom_lo = np.where(np.abs(mn) > 1e-15, np.abs(mn), 1.0)
    diff_lo = (mn - v) / denom_lo
    out[below & (diff_lo <= 0.10)] = "Warning"
    out[below & (diff_lo > 0.10)] = "Critical"

    above = rng & (v > mx)
    denom_hi = np.where(np.abs(mx) > 1e-15, np.abs(mx), 1.0)
    diff_hi = (v - mx) / denom_hi
    out[above & (diff_hi <= 0.10)] = "Warning"
    out[above & (diff_hi > 0.10)] = "Critical"

    # --- Min only ---
    min_only = mask_eval & ~np.isnan(mn) & np.isnan(mx)
    out[min_only & (v >= mn)] = "Normal"
    bad_m = min_only & (v < mn)
    denom_m = np.where(np.abs(mn) > 1e-15, np.abs(mn), 1.0)
    diff_m = (mn - v) / denom_m
    out[bad_m & (diff_m <= 0.10)] = "Warning"
    out[bad_m & (diff_m > 0.10)] = "Critical"

    # --- Max only ---
    max_only = mask_eval & np.isnan(mn) & ~np.isnan(mx)
    out[max_only & (v <= mx)] = "Normal"
    bad_x = max_only & (v > mx)
    denom_x = np.where(np.abs(mx) > 1e-15, np.abs(mx), 1.0)
    diff_x = (v - mx) / denom_x
    out[bad_x & (diff_x <= 0.10)] = "Warning"
    out[bad_x & (diff_x > 0.10)] = "Critical"

    return out


def detect_anomalies(sensor_df: pd.DataFrame, thresholds_df: pd.DataFrame) -> pd.DataFrame:
    """
    For each sensor record, generate:
    timestamp, sensor_name, value, threshold_used, alert_level, alert_message

    Optimized: threshold matching runs once per unique sensor (not per row), then
    classification is vectorized — large Excel files stay responsive.
    """
    threshold_table = build_threshold_table(thresholds_df)
    if sensor_df.empty:
        return pd.DataFrame(
            columns=[
                "timestamp",
                "sensor_name",
                "value",
                "threshold_used",
                "alert_level",
                "alert_message",
            ]
        )

    sensor_key = sensor_df["sensor_name"].astype(str)
    unique_sensors = sensor_key.unique()

    rows = []
    for s in unique_sensors:
        matched = best_threshold_match(s, threshold_table)
        if matched is None:
            rows.append(
                {
                    "sensor_name": s,
                    "min_threshold": np.nan,
                    "max_threshold": np.nan,
                    "threshold_used": "no_match",
                }
            )
        else:
            rows.append(
                {
                    "sensor_name": s,
                    "min_threshold": matched["min_threshold"],
                    "max_threshold": matched["max_threshold"],
                    "threshold_used": matched["threshold_used"],
                }
            )

    rules_df = pd.DataFrame(rows)
    merged = sensor_df.merge(rules_df, on="sensor_name", how="left")

    v = pd.to_numeric(merged["value"], errors="coerce").to_numpy(dtype=float)
    mn = pd.to_numeric(merged["min_threshold"], errors="coerce").to_numpy(dtype=float)
    mx = pd.to_numeric(merged["max_threshold"], errors="coerce").to_numpy(dtype=float)

    alert_level_arr = classify_alert_vectorized(v, mn, mx)
    no_match = merged["threshold_used"].astype(str).to_numpy() == "no_match"
    alert_level_arr = np.where(no_match, "Normal", alert_level_arr)

    al_series = pd.Series(alert_level_arr, index=merged.index)
    alert_message = (
        merged["sensor_name"].astype(str)
        + " = "
        + merged["value"].astype(str)
        + ", threshold = "
        + merged["threshold_used"].astype(str)
        + ", alert level = "
        + al_series.astype(str)
    )

    return pd.DataFrame(
        {
            "timestamp": merged["timestamp"],
            "sensor_name": merged["sensor_name"],
            "value": merged["value"],
            "threshold_used": merged["threshold_used"],
            "alert_level": al_series.values,
            "alert_message": alert_message.values,
        }
    )


def main() -> None:
    base = Path(r"c:\Users\zoro\OneDrive\Desktop\Dashboard pfe ocp")

    # Same files used in preprocessing step.
    thresholds_file = base / "notification   Alerte Engins.xlsx"
    sensor_file = base / "994F1_sensor_valeur_JAN.xlsx"

    thresholds_raw = prep.load_thresholds(str(thresholds_file))
    sensor_raw = prep.load_sensor_data(str(sensor_file))

    thresholds_clean = prep.preprocess_dataset(thresholds_raw, is_sensor=False)
    sensor_clean = prep.preprocess_dataset(sensor_raw, is_sensor=True)

    alerts_df = detect_anomalies(sensor_clean, thresholds_clean)

    print("\n=== ALERTS (FIRST ROWS) ===")
    print(alerts_df.head())

    print("\n=== NUMBER OF ALERTS BY LEVEL ===")
    print(alerts_df["alert_level"].value_counts())

    print("\nLogic used:")
    print("- Sensor values are matched to the closest threshold rule by simple text matching.")
    print("- If inside threshold: Normal.")
    print("- If outside by <= 10%: Warning.")
    print("- If outside by > 10%: Critical.")
    print("- Supports max-only, min-only, and min-max range thresholds.")


if __name__ == "__main__":
    main()
