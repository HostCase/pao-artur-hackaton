# ЕТУ Помощник

Приложение для студентов ЛЭТИ: расписание, карьерные события, поиск мест в окнах между парами.

## Запуск

### Бэкенд

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

API доступен на `http://localhost:8000`  
Swagger UI: `http://localhost:8000/docs`

### Фронтенд

```bash
cd frontend
npm install
npm run dev
```

Открыть `http://localhost:3000`

> Бэкенд должен быть запущен — фронтенд проксирует `/api` на `localhost:8000`.

## Структура проекта

```
├── backend/          # FastAPI приложение
│   ├── app/
│   │   ├── api/      # Роутеры
│   │   ├── core/     # Бизнес-логика
│   │   ├── models/   # SQLAlchemy модели
│   │   ├── schemas/  # Pydantic схемы
│   │   └── services/ # Внешние API (ETU, KudaGo, 2GIS, Яндекс)
│   └── requirements.txt
└── frontend/         # React + Vite + TypeScript
    └── src/
        ├── api/      # API клиент и типы
        ├── components/
        └── pages/
```

## Переменные окружения (backend/.env)

| Переменная | Описание |
|---|---|
| `ETU_API_BASE` | Базовый URL ETU Digital API |
| `YANDEX_GEOCODER_API_KEY` | Ключ геокодера Яндекс |
| `YANDEX_ROUTER_API_KEY` | Ключ роутера Яндекс |
| `TWOGIS_API_KEY` | Ключ 2GIS (по умолчанию `demo`) |
| `JWT_SECRET` | Секрет для JWT токенов |
| `DATABASE_URL` | URL базы данных (по умолчанию SQLite) |
