# Pipeline

# Data Ingestion Pipeline

This folder contains the data ingestion pipeline developed for the Ridgeback Logistics fleet data assessment.

## Purpose

The pipeline automates the ingestion of incoming fleet telemetry data and makes it available for downstream processing and analysis.

## Pipeline Workflow

1.n8n Workflow Trigger: n8n initiates the ingestion workflow when new telemetry data is received.
2.Receive Data: Incoming fleet telemetry CSV files are picked up for processing.
3.Data Validation: Python scripts validate the incoming data.
4.Data Processing: Python and Pandas process and prepare the telemetry records.
5.Database Loading:Processed records are loaded into the SQLite database.
6.Dashboard Integration:The database makes the processed data available to the dashboard for analysis.

## Technology Stack

- n8n – Workflow automation
- Python – Data processing
- Pandas – Data manipulation
- SQLite – Data storage

## Folder Contents

This folder contains the ingestion pipeline implementation and supporting n8n workflow configuration files.
