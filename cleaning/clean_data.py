
import pandas as pd
import sqlite3

from pathlib import Path


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"
INCOMING_DIR = DATA_DIR / "incoming"

DATABASE_PATH = DATA_DIR / "ridgeback.db"

EXPECTED_COLUMNS = [
    "DateAndTime",
    "RefNo.",
    "BranchName",
    "TxFlagStrings",
    "RunHours",
    "DriverName",
    "DriverSurname"
]


# --------------------------------------------------
# 1. LOAD MACHINE LIST
# --------------------------------------------------

def load_machine_list():

    machine_file = DATA_DIR / "machine_list.csv"

    machines = pd.read_csv(
        machine_file,
        dtype={"RefNo.": "string"}
    )

    machines["RefNo."] = machines["RefNo."].str.strip()

    machines["BranchName"] = machines["BranchName"].str.strip()

    machines["MachineType"] = machines["MachineType"].str.strip()

    machine_refs = set(machines["RefNo."].dropna())

    return machines, machine_refs


# --------------------------------------------------
# 2. LOAD TELEMETRY FILES
# --------------------------------------------------



def load_telemetry_file(filename):

    file_path = INCOMING_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Telemetry file not found: {filename}"
        )

    # Alternative column names used by the data provider
    column_mapping = {
        "Ref No": "RefNo.",
        "Ref No.": "RefNo.",
        "Branch Name": "BranchName"
    }

    df = pd.read_csv(
        file_path,
        dtype=str
    )

    # Standardise column names
    df.columns = df.columns.str.strip()

    df = df.rename(columns=column_mapping)

    missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"{filename} is missing columns: {missing_columns}"
        )

    df["source_file"] = filename

    print(f"Successfully loaded: {filename}")
    print(f"Records extracted: {len(df)}")

    return df




# --------------------------------------------------
# 3. STANDARDISE TEXT
# --------------------------------------------------

def standardise_text(df):

    df = df.copy()

    text_columns = [
        "RefNo.",
        "BranchName",
        "TxFlagStrings",
        "DriverName",
        "DriverSurname"
    ]

    for column in text_columns:

        df[column] = df[column].astype("string").str.strip()

    df["BranchName"] = df["BranchName"].str.replace(
        r"^Ridgeback\s+",
        "",
        case=False,
        regex=True
    )

    return df


# --------------------------------------------------
# 4. CONVERT DATA TYPES
# --------------------------------------------------


def convert_data_types(df):

    df = df.copy()

    # Convert dates using the correct format for each record.
    date_values = df["DateAndTime"].astype("string").str.strip()

    converted_dates = pd.Series(
        pd.NaT,
        index=df.index,
        dtype="datetime64[ns]"
    )

    # Format 1: ISO (YYYY-MM-DDTHH:MM:SS)
    iso_mask = date_values.str.match(
        r"^\d{4}-\d{2}-\d{2}T"
    )

    converted_dates.loc[iso_mask] = pd.to_datetime(
        date_values.loc[iso_mask],
        format="ISO8601",
        errors="coerce"
    )

    # Format 2: DD/MM/YYYY HH:MM:SS
    alternate_mask = date_values.str.match(
        r"^\d{2}/\d{2}/\d{4}"
    )

    converted_dates.loc[alternate_mask] = pd.to_datetime(
        date_values.loc[alternate_mask],
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce"
    )

    df["DateAndTime"] = converted_dates

    df["RunHours"] = pd.to_numeric(
        df["RunHours"],
        errors="coerce"
    )

    return df



# --------------------------------------------------
# 5. REMOVE DUPLICATES
# --------------------------------------------------

def remove_duplicates(df):

    before = len(df)

    df = df.drop_duplicates(
        subset=EXPECTED_COLUMNS
    ).copy()

    removed = before - len(df)

    print(f"Duplicate records removed: {removed}")

    return df


# --------------------------------------------------
# 6. VALIDATE RECORDS
# --------------------------------------------------

def validate_records(df, machine_refs):

    df = df.copy()

    reasons = pd.Series(
        "",
        index=df.index,
        dtype="string"
    )

    def add_reason(mask, reason):

        reasons.loc[mask] = reasons.loc[mask].apply(
            lambda current: (
                current + "; " if current else ""
            ) + reason
        )

    add_reason(
        df["DateAndTime"].isna(),
        "invalid_timestamp"
    )

    add_reason(
        df["RunHours"].isna() | (df["RunHours"] < 0),
        "invalid_run_hours"
    )

    add_reason(
        df["RefNo."].isna() | (df["RefNo."] == ""),
        "missing_machine_reference"
    )

    add_reason(
        df["TxFlagStrings"].isna() | (df["TxFlagStrings"] == ""),
        "missing_event_type"
    )

    add_reason(
        ~df["RefNo."].isin(machine_refs)
        & df["RefNo."].notna()
        & (df["RefNo."] != ""),
        "unknown_machine_reference"
    )

    rejected_mask = reasons != ""

    clean_df = df.loc[~rejected_mask].copy()

    rejected_df = df.loc[rejected_mask].copy()

    rejected_df["rejection_reason"] = reasons.loc[
        rejected_mask
    ]

    print(f"Valid records: {len(clean_df)}")
    print(f"Rejected records: {len(rejected_df)}")

    return clean_df, rejected_df


# --------------------------------------------------
# 7. FLAG RUNHOURS ANOMALIES
# --------------------------------------------------


def flag_runhours_anomalies(df, connection):

    df = df.copy()

    df = df.sort_values(
        ["RefNo.", "DateAndTime"],
        kind="stable"
    )

    # Compare readings within the new file.
    df["previous_run_hours"] = (
        df.groupby("RefNo.")["RunHours"].shift(1)
    )

    # Compare the first reading for each machine
    # against its latest reading already stored in SQLite.
    for machine_ref in df["RefNo."].dropna().unique():

        previous_record = connection.execute(
            """
            SELECT RunHours
            FROM telemetry
            WHERE "RefNo." = ?
            ORDER BY DateAndTime DESC, id DESC
            LIMIT 1
            """,
            (machine_ref,)
        ).fetchone()

        machine_rows = df.index[
            df["RefNo."] == machine_ref
        ]

        first_index = machine_rows[0]

        if previous_record is not None:
            if pd.isna(df.loc[first_index, "previous_run_hours"]):
                df.loc[first_index, "previous_run_hours"] = (
                    previous_record[0]
                )

    # Flag decreases.
    df["runhours_decreased"] = (
        df["RunHours"] < df["previous_run_hours"]
    )

    anomaly_count = df["runhours_decreased"].sum()

    print(f"RunHours decreases flagged: {anomaly_count}")

    return df



# --------------------------------------------------
# 8. CREATE DATABASE TABLES
# --------------------------------------------------

def create_database_tables(connection):

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS machines (
            "RefNo." TEXT PRIMARY KEY,
            BranchName TEXT,
            MachineType TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            DateAndTime TEXT,
            "RefNo." TEXT,
            BranchName TEXT,
            TxFlagStrings TEXT,
            RunHours REAL,
            DriverName TEXT,
            DriverSurname TEXT,
            source_file TEXT,
            previous_run_hours REAL,
            runhours_decreased INTEGER,
            FOREIGN KEY ("RefNo.") REFERENCES machines("RefNo.")
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rejected_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            DateAndTime TEXT,
            "RefNo." TEXT,
            BranchName TEXT,
            TxFlagStrings TEXT,
            RunHours REAL,
            DriverName TEXT,
            DriverSurname TEXT,
            source_file TEXT,
            rejection_reason TEXT
        )
    """)

    connection.commit()


# --------------------------------------------------
# 9. LOAD DATA INTO DATABASE
# --------------------------------------------------



def load_data_to_database(
    connection,
    machines,
    clean_df,
    rejected_df
):

    # Insert machines without duplicating existing records.
    for row in machines.itertuples(index=False, name=None):

        connection.execute(
            """
            INSERT OR IGNORE INTO machines (
                "RefNo.",
                BranchName,
                MachineType
            )
            VALUES (?, ?, ?)
            """,
            tuple(
                None if pd.isna(value) else str(value)
                for value in row
            )
        )

    # Prepare telemetry timestamps for SQLite.
    clean_df = clean_df.copy()

    clean_df["DateAndTime"] = (
        clean_df["DateAndTime"].dt.strftime("%Y-%m-%d %H:%M:%S")
    )

    rejected_df = rejected_df.copy()

    rejected_df["DateAndTime"] = (
        rejected_df["DateAndTime"].dt.strftime("%Y-%m-%d %H:%M:%S")
    )

    # Insert valid telemetry records.
    clean_df.to_sql(
        "telemetry",
        connection,
        if_exists="append",
        index=False
    )

    # Insert rejected records for auditing.
    rejected_df.to_sql(
        "rejected_records",
        connection,
        if_exists="append",
        index=False
    )

    print("Database loading completed.")





# --------------------------------------------------
# 10. PROCESS ONE TELEMETRY FILE
# --------------------------------------------------

def process_file(filename):

    print(f"\nSTARTING PROCESSING: {filename}\n")

    # Load machine register.
    machines, machine_refs = load_machine_list()

    # Load only the requested telemetry file.
    telemetry_df = load_telemetry_file(filename)

    # Clean and validate the data.
    telemetry_df = standardise_text(telemetry_df)

    telemetry_df = convert_data_types(telemetry_df)

    telemetry_df = remove_duplicates(telemetry_df)

    clean_df, rejected_df = validate_records(
        telemetry_df,
        machine_refs
    )

    # Connect to SQLite.
    connection = sqlite3.connect(DATABASE_PATH)

    try:

        connection.execute("PRAGMA foreign_keys = ON")

        # Ensure database tables exist.
        create_database_tables(connection)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_file TEXT UNIQUE,
                processed_at TEXT,
                records_loaded INTEGER,
                records_rejected INTEGER,
                status TEXT
            )
        """)

        # Check whether this file was already processed.
        existing_file = connection.execute(
            """
            SELECT status
            FROM ingestion_log
            WHERE source_file = ?
            """,
            (filename,)
        ).fetchone()

        if existing_file and existing_file[0] == "SUCCESS":
            print(f"File already processed: {filename}")

            return {
                "status": "already_processed",
                "filename": filename
            }

        # Compare RunHours against existing database history.
        clean_df = flag_runhours_anomalies(
            clean_df,
            connection
        )

        # Save valid and rejected records.
        load_data_to_database(
            connection,
            machines,
            clean_df,
            rejected_df
        )

        # Record successful processing.
        connection.execute(
            """
            INSERT INTO ingestion_log (
                source_file,
                processed_at,
                records_loaded,
                records_rejected,
                status
            )
            VALUES (?, datetime('now'), ?, ?, 'SUCCESS')
            ON CONFLICT(source_file) DO UPDATE SET
                processed_at = datetime('now'),
                records_loaded = excluded.records_loaded,
                records_rejected = excluded.records_rejected,
                status = 'SUCCESS'
            """,
            (
                filename,
                len(clean_df),
                len(rejected_df)
            )
        )

        connection.commit()

        print(f"\nPROCESSING COMPLETED: {filename}")

        return {
            "status": "success",
            "filename": filename,
            "records_loaded": len(clean_df),
            "records_rejected": len(rejected_df)
        }

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()

