FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем содержимое bot/ в /app/bot/ — чтобы работали импорты вида "from bot.handlers import ..."
COPY . bot/

ENV PYTHONPATH=/app

CMD ["python", "-m", "bot.main"]
