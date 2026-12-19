FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY fetch_labels.py .

ENV OUTPUT_DIR=/app/data
CMD ["python", "fetch_labels.py"]
