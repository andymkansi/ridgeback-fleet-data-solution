
FROM python:3.12-slim

WORKDIR /ridgeback

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

CMD ["uvicorn", "pipeline.worker:app", "--host", "0.0.0.0", "--port", "8000"]
