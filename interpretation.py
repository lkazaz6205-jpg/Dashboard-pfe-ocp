from pathlib import Path
import re
import unicodedata
import pandas as pd

import preprocessing as prep
import anomaly_detection as ad


def normalize_text(text: str) -> str:
    """Normalize text for easy keyword matching."""
    text = str(text).lower().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9\s_]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def get_failure_description_column(failure_df: pd.DataFrame) -> str | None:
    """Find the most likely column containing failure descriptions."""
    for col in failure_df.columns:
        c = normalize_text(col)
        if "anomalie" in c or "anomaly" in c or "failure" in c or "defaut" in c:
            return col
    return None


def build_keyword_mapping() -> dict[str, str]:
    """
    Manual beginner-friendly mapping from sensor keywords to possible failures.
    """
    return {
        "temperature": "Engine overheating or cooling system fault",
        "echappement": "Exhaust system overheating or combustion issue",
        "huile": "Lubrication issue or oil pressure problem",
        "pression": "Pressure circuit fault or sensor/line leak",
        "tension": "Electrical system instability or battery/alternator issue",
        "regime": "Engine speed/rotation irregularity",
        "carburant": "Fuel system issue (supply, filtration, injector)",
        "hydraulique": "Hydraulic circuit fault (leak, pump, or valve issue)",
        "transmission": "Transmission fault (gear/torque/converter issue)",
        "direction": "Steering circuit issue",
        "moteur": "Engine control or mechanical issue",
    }


def find_history_examples(failure_df: pd.DataFrame, desc_col: str, sensor_name: str, max_examples: int = 2) -> list[str]:
    """
    Search simple keyword overlaps between sensor name and historical failures.
    Return a small list of matching historical descriptions.
    """
    sensor_norm = normalize_text(sensor_name)
    tokens = [t for t in sensor_norm.split() if len(t) >= 4]

    if not tokens:
        return []

    history_text = failure_df[desc_col].astype(str).fillna("")
    history_norm = history_text.apply(normalize_text)

    mask = pd.Series(False, index=failure_df.index)
    for t in tokens:
        mask = mask | history_norm.str.contains(rf"\b{re.escape(t)}\b", regex=True)

    matches = failure_df.loc[mask, desc_col].dropna().astype(str).head(max_examples).tolist()
    return matches


def interpret_one_anomaly(sensor_name: str, failure_df: pd.DataFrame, desc_col: str | None) -> tuple[str, str]:
    """
    Build:
    - possible_failure
    - interpretation_message
    """
    mapping = build_keyword_mapping()
    sensor_norm = normalize_text(sensor_name)

    # 1) Manual keyword mapping
    possible_failure = "General sensor anomaly - requires technician review"
    for key, value in mapping.items():
        if key in sensor_norm:
            possible_failure = value
            break

    # 2) Optional historical examples
    history_snippets = []
    if desc_col is not None:
        history_snippets = find_history_examples(failure_df, desc_col, sensor_name, max_examples=2)

    if history_snippets:
        interpretation_message = (
            f"This anomaly may be related to: {possible_failure}. "
            f"Similar historical failures include: {history_snippets[0]}"
        )
    else:
        interpretation_message = (
            f"This anomaly may be related to: {possible_failure}. "
            "No close historical text match was found."
        )

    return possible_failure, interpretation_message


def add_failure_interpretation(alerts_df: pd.DataFrame, failure_df: pd.DataFrame) -> pd.DataFrame:
    """
    Add interpretation columns to alerts dataframe:
    - possible_failure
    - interpretation_message
    """
    out = alerts_df.copy()
    desc_col = get_failure_description_column(failure_df)

    # Faster approach: interpret each unique sensor once, then map.
    unique_sensors = out["sensor_name"].astype(str).fillna("unknown").unique().tolist()
    sensor_to_failure = {}
    sensor_to_message = {}

    for sensor_name in unique_sensors:
        possible_failure, msg = interpret_one_anomaly(sensor_name, failure_df, desc_col)
        sensor_to_failure[sensor_name] = possible_failure
        sensor_to_message[sensor_name] = msg

    out["possible_failure"] = out["sensor_name"].astype(str).map(sensor_to_failure)
    out["interpretation_message"] = out["sensor_name"].astype(str).map(sensor_to_message)
    return out


def main() -> None:
    base = Path(r"c:\Users\zoro\OneDrive\Desktop\Dashboard pfe ocp")

    thresholds_file = base / "notification   Alerte Engins.xlsx"
    sensor_file = base / "994F1_sensor_valeur_JAN.xlsx"
    failure_file = base / "994F1_export_ 31-12-2024 01-01-2026 23-02-2026.xlsx"

    # Load + clean
    thresholds_clean = prep.preprocess_dataset(prep.load_thresholds(str(thresholds_file)))
    sensor_clean = prep.preprocess_dataset(prep.load_sensor_data(str(sensor_file)), is_sensor=True)
    failure_clean = prep.preprocess_dataset(prep.load_failure_history(str(failure_file)))

    # Build alerts from step 3
    alerts_df = ad.detect_anomalies(sensor_clean, thresholds_clean)

    # Add interpretations
    interpreted_df = add_failure_interpretation(alerts_df, failure_clean)

    # Show requested outputs
    print("\n=== INTERPRETED ALERTS (FIRST ROWS) ===")
    print(interpreted_df.head())

    print("\n=== EXAMPLES OF INTERPRETATION MESSAGES ===")
    for msg in interpreted_df["interpretation_message"].dropna().head(5).tolist():
        print("-", msg)

    print("\nMethod used:")
    print("- Simple keyword mapping from sensor names to common failure categories.")
    print("- Optional keyword search in historical failure descriptions to add context.")
    print("- No machine learning and no complex NLP.")


if __name__ == "__main__":
    main()
