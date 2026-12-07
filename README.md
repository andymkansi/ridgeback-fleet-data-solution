# Ridgeback Logistics: fleet data assessment

Create a GitHub repo from the contents of this folder and do all your work there. Fill in the links below before you submit. The full brief came with the email you received.

| Item | Link |
| --- | --- |
| Live app |https://ridgeback-fleet-data-solution-j6krglbhi7ua5bfswcru7i.streamlit.app/ |
| Walkthrough video | |
| Solution design diagram | `docs/ridgeback_solution_design.drawio.pdf` |

## Checklist

- [ ] **Task 1.** Cleaning code and a data model
- [ ] **Task 2.** Ingestion pipeline in `pipeline/`, including exported n8n workflow JSON if you used n8n
- [ ] **Task 3.** Hosted dashboard and chat in `app/`, and `docs/chat_results.md` with 5 test questions and the answers
- [ ] **Task 4.** Solution design diagram in `docs/`, as the source file and a PNG or PDF
- [ ] No API keys in the repo or in front-end code
- [ ] The sections below are filled in

## Repo layout

```
data/
  incoming/          7 daily telemetry files (don't edit these)
  machine_list.csv   one row per machine
docs/
  fields_glossary.md what each column means
  chat_results.md    your chat test results (Task 3)
pipeline/            your ingestion pipeline (Task 2)
app/                 your dashboard and chat (Task 3)
```

## How to run the pipeline

The ingestion pipeline uses Docker, n8n and a Python FastAPI worker to process incoming fleet telemetry CSV files.

1. Start the Docker containers

Make sure Docker Desktop is running, then execute:
docker start ridgeback-n8n
docker start ridgeback-python-worker

2. Open n8n

Navigate to:

http://localhost:5678

Open the Ridgeback - Fleet Data Ingestion workflow.

3. Execute the workflow

Click Execute Workflow to start processing manually.


## Model used and why

GPT-4o mini was selected for the AI-powered Fleet Assistant because it provides a cost-effective way to support natural-language interactions with fleet data.

The model is accessed through OpenRouter using the OpenAI Python SDK

## Data model

The solution uses SQLite (data/ridgeback.db) as its relational database.

The database consists of four main tables:

Table
1.machines
2.telemetry
3.rejected_records
4.ingestion_log

## Assumptions

After reading the README and Field Glossary, my assessment is that the technical direction of the assessment is reasonably clear, but the requirements are not complete enough to start building confidently without reviewing the full assessment brief.
 
 My Assuption:
 
The problem statement
Ridgeback Logistics has fleet machine/vehicle telemetry data collected over seven days. The company needs a solution that can transform this raw operational data into meaningful information that helps the business understand fleet performance and make better decisions.

## AI tools used

1.OpenRouter
-API integration for the AI-powered fleet chat interface.

2-OpenRouter-hosted LLM
-Generates natural-language responses using fleet information retrieved from the database.
3.ChatGPT
-Python debugging  and documentation supporta and some techincal design 
4.Python /N8N/Streamlit/SQLlite officail documentations were mostly used 
## What I would do next

1.Dashboard improvements: Add more fleet performance indicators and historical trend analysis.

2.AI chat improvements: Expand the AI assistant's ability to answer more complex fleet-related questions using SQL-generated context.

3.Cloud deployment: Move the local Docker-based services and SQLite database to a more scalable hosting environment if required.

