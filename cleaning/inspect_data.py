"""Inspect fleet telemetry data before cleaning."""

from pathlib import Path

import pandas as pd
import pandas as pd
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"
INCOMING_DIR = DATA_DIR / "incoming"


EXPECTED_COLUMNS = [
    "DateAndTime",
    "RefNo.",
    "BranchName",
    "TxFlagStrings",
    "RunHours",
    "DriverName",
    "DriverSurname"
]


def load_machine_list():
    """
    Load machine reference data and return valid machine references.
    """

    machine_file = DATA_DIR / "machine_list.csv"

    if not machine_file.exists():
        raise FileNotFoundError(
            f"Machine list not found: {machine_file}"
        )

    machines = pd.read_csv(
        machine_file,
        dtype={"RefNo.": "string"}
    )

    machine_refs = set(
        machines["RefNo."].str.strip().dropna()
    )

    return machine_refs

def get_telemetry_files():
    """
    Find all daily telemetry CSV files.
    """

    files = sorted(
        INCOMING_DIR.glob("*_DailyTelemetryData.csv")
    )

    if not files:
        raise FileNotFoundError(
            f"No telemetry files found in: {INCOMING_DIR}"
        )

    return files


def inspect_file(file, machine_refs):
    """
    Inspect one telemetry file for data quality issues.
    """

    print("\n" + "=" * 60)
    print(f"FILE: {file.name}")
    print("=" * 60)

    df = pd.read_csv(
        file,
        dtype={"RefNo.": "string"}
    )


    missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)

    if missing_columns:
        print("Missing columns:", missing_columns)
        return

    print(f"\nTotal records: {len(df)}")

    print("\nMissing values:")

    print(df.isnull().sum())

    print("\nExact duplicate records:")

    print(df.duplicated().sum())

    timestamps = pd.to_datetime(
        df["DateAndTime"],
        errors="coerce"
    )

    print("\nInvalid timestamps:")

    print(timestamps.isna().sum())

    run_hours = pd.to_numeric(
        df["RunHours"],
        errors="coerce"
    )

    invalid_run_hours = (
        run_hours.isna() | (run_hours < 0)
    )

    print("\nInvalid RunHours:")

    print(invalid_run_hours.sum())

    refs = df["RefNo."].str.strip()

    unmatched = set(
        refs.dropna()
    ) - machine_refs

    print("\nUnmatched machine references:")

    if unmatched:
        print(unmatched)
    else:
        print("None")


def main():
    """
    Execute the complete data inspection process.
    """

    print("RIDGEBACK LOGISTICS - DATA INSPECTION")

    machine_refs = load_machine_list()

    files = get_telemetry_files()

    print(f"\nMachine references loaded: {len(machine_refs)}")
    print(f"Telemetry files found: {len(files)}")

    for file in files:

        inspect_file(
            file,
            machine_refs
        )

    print("\n" + "=" * 60)
    print("DATA INSPECTION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
