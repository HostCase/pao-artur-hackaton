FROM python:3.12-slim
WORKDIR /app

# psycopg2-binary нужен libpq — устанавливаем системные зависимости
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY workers/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY workers/ workers/

ENV PYTHONPATH=/app

CMD ["python", "-m", "workers.gtfs_importer.main"]
