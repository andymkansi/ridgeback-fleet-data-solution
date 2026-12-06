
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from cleaning.clean_data import process_file


app = FastAPI(title="Ridgeback Python Worker")

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
INCOMING_DIR = DATA_DIR / "incoming"
DATABASE_PATH = DATA_DIR / "ridgeback.db"


class FileRequest(BaseModel):
    filename: str


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Ridgeback Python worker is running"
    }


@app.get("/files/new")
def detect_new_files():

    all_files = sorted(
        INCOMING_DIR.glob("*_DailyTelemetryData.csv")
    )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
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

        cursor = connection.execute("""
            SELECT source_file
            FROM ingestion_log
            WHERE status = 'SUCCESS'
        """)

        processed_files = {
            row[0] for row in cursor.fetchall()
        }

    finally:
        connection.close()

    new_files = [
        file.name
        for file in all_files
        if file.name not in processed_files
    ]

    return {
        "total_files_found": len(all_files),
        "previously_processed": len(processed_files),
        "new_files_count": len(new_files),
        "new_files": new_files
    }


@app.post("/files/process")
def process_telemetry_file(request: FileRequest):

    filename = request.filename

    # Only accept filenames, not folder paths.
    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    if not filename.endswith("_DailyTelemetryData.csv"):
        raise HTTPException(
            status_code=400,
            detail="Invalid telemetry filename"
        )

    try:
        return process_file(filename)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
