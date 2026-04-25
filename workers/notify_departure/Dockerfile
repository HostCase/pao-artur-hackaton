FROM python:3.12-slim
WORKDIR /app

COPY workers/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY workers/ workers/

ENV PYTHONPATH=/app

CMD ["python", "-m", "workers.notify_departure.main"]
