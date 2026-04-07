from pathlib import Path
import pandas as pd


def inspect_excel_files(folder_path: str) -> None:
    folder = Path(folder_path)
    excel_extensions = {".xlsx", ".xlsm", ".xls"}
    excel_files = sorted(
        [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in excel_extensions]
    )

    print(f"Found {len(excel_files)} Excel file(s) in: {folder}\n")

    for file_path in excel_files:
        print("=" * 100)
        print(f"FILE: {file_path.name}")

        try:
            workbook = pd.ExcelFile(file_path, engine="openpyxl")
        except Exception as e:
            print(f"Could not open workbook: {e}\n")
            continue

        print("SHEETS:", ", ".join(workbook.sheet_names))

        for sheet_name in workbook.sheet_names:
            print("-" * 100)
            print(f"SHEET: {sheet_name}")

            try:
                df = pd.read_excel(file_path, sheet_name=sheet_name, engine="openpyxl")
            except Exception as e:
                print(f"Could not read sheet: {e}")
                continue

            print("Columns:")
            print(list(df.columns))

            print("\nData types:")
            print(df.dtypes)

            print("\nFirst 5 rows:")
            if df.empty:
                print("(empty sheet)")
            else:
                print(df.head(5).to_string(index=False))

            print()

        print()


if __name__ == "__main__":
    # Change this path if you move the script.
    project_folder = r"c:\Users\zoro\OneDrive\Desktop\Dashboard pfe ocp"
    inspect_excel_files(project_folder)
