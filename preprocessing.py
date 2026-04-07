from pathlib import Path
import re
import pandas as pd


# -----------------------------
# 1) LOAD DATA
# -----------------------------
def load_thresholds(file_path: str) -> pd.DataFrame:
    """
    Load thresholds/alerts Excel file.
    We detect the real header row because this export often has unnamed columns.
    """
    raw = pd.read_excel(file_path, engine="openpyxl", header=None)

    # Look for a row that likely contains threshold metadata headers.
    header_row = 0
    for i in range(min(20, len(raw))):
        row_text = " ".join(raw.iloc[i].fillna("").astype(str).str.lower().tolist())
        if "seuil" in row_text or "param" in row_text:
            header_row = i
            break

    df = pd.read_excel(file_path, engine="openpyxl", header=header_row)
    return df


def load_failure_history(file_path: str) -> pd.DataFrame:
    """
    Load failure history export.
    """
    return pd.read_excel(file_path, engine="openpyxl")


def load_sensor_data(file_path: str) -> pd.DataFrame:
    """
    Load sensor data export.
    Some files are clean, others include metadata rows before real headers.
    """
    # First try normal read.
    df = pd.read_excel(file_path, engine="openpyxl")

    # If many columns are unnamed, re-read with detected header row.
    unnamed_ratio = sum(str(c).lower().startswith("unnamed") for c in df.columns) / max(
        len(df.columns), 1
    )
    if unnamed_ratio >= 0.5:
        raw = pd.read_excel(file_path, engine="openpyxl", header=None)
        header_row = 0
        for i in range(min(30, len(raw))):
            row_text = " ".join(raw.iloc[i].fillna("").astype(str).str.lower().tolist())
            if "param" in row_text and ("heure" in row_text or "code" in row_text):
                header_row = i
                break
        df = pd.read_excel(file_path, engine="openpyxl", header=header_row)

    return df


# -----------------------------
# 2) CLEAN COLUMN NAMES
# -----------------------------
def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    - lowercase
    - trim spaces
    - replace spaces with underscore
    - remove duplicate underscores
    """
    df = df.copy()
    cleaned = []
    for col in df.columns:
        c = str(col).strip().lower()
        c = c.replace(" ", "_")
        c = re.sub(r"_+", "_", c)
        cleaned.append(c)
    df.columns = cleaned
    return df


# -----------------------------
# 3) CONVERT DATE COLUMNS
# -----------------------------
def convert_date_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert likely date/time columns to pandas datetime.
    We use column names and safe conversion (errors='coerce').
    """
    df = df.copy()
    date_keywords = ["date", "heure", "time", "timestamp", "horodatage"]

    for col in df.columns:
        col_name = str(col).lower()
        if any(k in col_name for k in date_keywords):
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


# -----------------------------
# 4) STANDARDIZE SENSOR NAMES
# -----------------------------
def standardize_sensor_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Make sensor names consistent:
    - lowercase
    - no surrounding spaces
    - replace spaces with underscore
    """
    df = df.copy()
    sensor_candidates = ["paramètres_diagnostic", "parametres_diagnostic", "paramètre", "parametre", "sensor_name"]

    for col in df.columns:
        if col in sensor_candidates or "param" in col or "sensor" in col:
            if df[col].dtype == "object":
                df[col] = (
                    df[col]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .str.replace(" ", "_", regex=False)
                )
    return df


# -----------------------------
# 5) HANDLE MISSING VALUES
# -----------------------------
def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simple beginner-friendly strategy:
    - Numeric columns: fill missing with median (robust to outliers)
    - Text columns: fill missing with 'unknown'
    - Drop rows that are completely empty
    """
    df = df.copy()
    df = df.dropna(how="all")

    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
        else:
            df[col] = df[col].fillna("unknown")
    return df


# -----------------------------
# 6) WIDE -> LONG (IF NEEDED)
# -----------------------------
def to_long_sensor_format(df: pd.DataFrame) -> pd.DataFrame:
    """
    If sensor data is wide (many sensor columns), convert to long format:
    [timestamp, sensor_name, value]

    If already close to long format (has one sensor-name column + one value column),
    keep as-is and return a normalized 3-column view when possible.
    """
    df = df.copy()

    # Guess timestamp column
    timestamp_col = None
    for c in df.columns:
        if any(k in c for k in ["heure", "date", "time", "timestamp", "horodatage"]):
            timestamp_col = c
            break

    # Guess existing long-format columns
    sensor_col = None
    for c in df.columns:
        if "param" in c or "sensor" in c:
            sensor_col = c
            break

    value_col = None
    for preferred in ["valeur_moyenne", "value", "valeur", "valeur_maximale", "valeur_minimale"]:
        if preferred in df.columns:
            value_col = preferred
            break

    # Case A: already long-like
    if timestamp_col and sensor_col and value_col:
        out = df[[timestamp_col, sensor_col, value_col]].copy()
        out.columns = ["timestamp", "sensor_name", "value"]
        return out

    # Case B: wide format -> melt
    if timestamp_col:
        id_vars = [timestamp_col]
        value_vars = [c for c in df.columns if c not in id_vars]
        out = df.melt(
            id_vars=id_vars,
            value_vars=value_vars,
            var_name="sensor_name",
            value_name="value",
        )
        out = out.rename(columns={timestamp_col: "timestamp"})
        return out

    # Fallback: if no timestamp found, return original.
    return df


def preprocess_dataset(df: pd.DataFrame, is_sensor: bool = False) -> pd.DataFrame:
    """
    Apply common preprocessing steps.
    """
    df = clean_column_names(df)
    df = convert_date_columns(df)
    df = standardize_sensor_names(df)
    df = handle_missing_values(df)

    if is_sensor:
        df = to_long_sensor_format(df)

    return df


def main() -> None:
    base = Path(r"c:\Users\zoro\OneDrive\Desktop\Dashboard pfe ocp")

    # You can change these three paths if needed.
    thresholds_file = base / "notification   Alerte Engins.xlsx"
    failure_file = base / "994F1_export_ 31-12-2024 01-01-2026 23-02-2026.xlsx"
    sensor_file = base / "994F1_sensor_valeur_JAN.xlsx"

    # Load
    thresholds_df = load_thresholds(str(thresholds_file))
    failure_df = load_failure_history(str(failure_file))
    sensor_df = load_sensor_data(str(sensor_file))

    # Preprocess
    thresholds_clean = preprocess_dataset(thresholds_df, is_sensor=False)
    failure_clean = preprocess_dataset(failure_df, is_sensor=False)
    sensor_clean = preprocess_dataset(sensor_df, is_sensor=True)

    # Preview
    print("\n=== THRESHOLDS (CLEANED) - HEAD ===")
    print(thresholds_clean.head())

    print("\n=== FAILURE HISTORY (CLEANED) - HEAD ===")
    print(failure_clean.head())

    print("\n=== SENSOR DATA (CLEANED) - HEAD ===")
    print(sensor_clean.head())

    print("\nWhat was done:")
    print("- Loaded thresholds, failure history, and sensor files from Excel.")
    print("- Cleaned column names to lowercase with underscores.")
    print("- Converted date/time columns to datetime when detected.")
    print("- Standardized sensor names to lowercase with underscores.")
    print("- Handled missing values using median for numeric and 'unknown' for text.")
    print("- Converted sensor data to [timestamp, sensor_name, value] format when possible.")


if __name__ == "__main__":
    main()
