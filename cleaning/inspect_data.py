
import pandas as pd
from pathlib import Path


# =====================================================
# PROJECT DIRECTORIES
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"
INCOMING_DIR = DATA_DIR / "incoming"


# =====================================================
# EXPECTED TELEMETRY COLUMNS
# =====================================================

EXPECTED_COLUMNS = [
    "DateAndTime",
    "RefNo.",
    "BranchName",
    "TxFlagStrings",
    "RunHours",
    "DriverName",
    "DriverSurname"
]


# =====================================================
# FUNCTION 1: LOAD MACHINE LIST
# =====================================================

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


# =====================================================
# FUNCTION 2: FIND TELEMETRY FILES
# =====================================================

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


# =====================================================
# FUNCTION 3: INSPECT ONE TELEMETRY FILE
# =====================================================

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

    # -----------------------------------------------
    # Check expected columns
    # -----------------------------------------------

    missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)

    if missing_columns:
        print("Missing columns:", missing_columns)
        return

    print(f"\nTotal records: {len(df)}")

    # -----------------------------------------------
    # Missing values
    # -----------------------------------------------

    print("\nMissing values:")

    print(df.isnull().sum())

    # -----------------------------------------------
    # Exact duplicate records
    # -----------------------------------------------

    print("\nExact duplicate records:")

    print(df.duplicated().sum())

    # -----------------------------------------------
    # Invalid timestamps
    # -----------------------------------------------

    timestamps = pd.to_datetime(
        df["DateAndTime"],
        errors="coerce"
    )

    print("\nInvalid timestamps:")

    print(timestamps.isna().sum())

    # -----------------------------------------------
    # Invalid RunHours
    # -----------------------------------------------

    run_hours = pd.to_numeric(
        df["RunHours"],
        errors="coerce"
    )

    invalid_run_hours = (
        run_hours.isna() | (run_hours < 0)
    )

    print("\nInvalid RunHours:")

    print(invalid_run_hours.sum())

    # -----------------------------------------------
    # Unmatched machine references
    # -----------------------------------------------

    refs = df["RefNo."].str.strip()

    unmatched = set(
        refs.dropna()
    ) - machine_refs

    print("\nUnmatched machine references:")

    if unmatched:
        print(unmatched)
    else:
        print("None")


# =====================================================
# FUNCTION 4: MAIN EXECUTION
# =====================================================

def main():
    """
    Execute the complete data inspection process.
    """

    print("RIDGEBACK LOGISTICS - DATA INSPECTION")

    # Load machine references
    machine_refs = load_machine_list()

    # Find telemetry files
    files = get_telemetry_files()

    print(f"\nMachine references loaded: {len(machine_refs)}")
    print(f"Telemetry files found: {len(files)}")

    # Inspect each telemetry file
    for file in files:

        inspect_file(
            file,
            machine_refs
        )

    print("\n" + "=" * 60)
    print("DATA INSPECTION COMPLETED")
    print("=" * 60)


# =====================================================
# SCRIPT ENTRY POINT
# =====================================================

if __name__ == "__main__":
    main()
