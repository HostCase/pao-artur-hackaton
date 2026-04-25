# Backend — ETU Helper

Бэкенд для двух модулей:

- **Модуль 1. Умное расписание** — расписание группы из `digital.etu.ru`, расчёт времени выхода через Яндекс Карты, push-уведомления об отмене / смене аудитории / времени выхода, время перехода между корпусами.
- **Модуль 3. Карьерный трекер** — мероприятия из `researchinspb.ru` ранжируются по специальности и дисциплинам студента (`digital.etu.ru/trajectories/api`), напоминания о дедлайнах за 3 и 1 день, отметка участия и роль, экспорт PDF-портфолио.

## Стек

- FastAPI + Uvicorn
- SQLAlchemy 2 (SQLite по умолчанию, легко переключить на Postgres через `DATABASE_URL`)
- httpx — async-клиенты внешних API
- APScheduler — фоновые задачи
- ReportLab — генерация PDF-портфолио
- python-jose + passlib — JWT-авторизация

## Структура

```
backend/
├── app/
│   ├── api/         # FastAPI-роуты (auth, schedule, career, portfolio)
│   ├── core/        # Бизнес-логика (security, расписание, карьера, PDF)
│   ├── models/      # SQLAlchemy-модели
│   ├── schemas/     # Pydantic-схемы запросов/ответов
│   ├── services/    # Клиенты внешних API (ETU, Yandex, researchinspb, push)
│   ├── tasks/       # APScheduler — обновление расписаний/событий, рассылки
│   ├── config.py
│   ├── database.py
│   └── main.py
├── requirements.txt
├── .env.example
└── run.py
```

## Запуск

### Требования

- Python 3.10+

### Шаги

**1. Перейди в папку бэкенда:**
```bash
cd backend
```

**2. Создай и активируй виртуальное окружение:**

```bash
# Создать
python -m venv .venv

# Активировать — macOS/Linux:
source .venv/bin/activate

# Активировать — Windows (cmd/PowerShell):
.venv\Scripts\activate
```

**3. Установи зависимости:**
```bash
pip install -r requirements.txt
```

**4. Создай файл `.env`:**

```bash
# macOS/Linux:
cp .env.example .env

# Windows:
copy .env.example .env
```

Открой `.env` и при необходимости подставь свои API-ключи Яндекса (`YANDEX_GEOCODER_API_KEY`, `YANDEX_ROUTER_API_KEY`). Без ключей сервер всё равно запустится — маршруты будут считаться приближённо.

**5. Запусти сервер:**
```bash
python run.py
```

После успешного запуска в консоли появится:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

Swagger UI с документацией всех эндпоинтов: **http://localhost:8000/docs**

## Эндпоинты

### Auth (`/api/auth`)
- `POST /register` — регистрация (email, пароль, опционально группа ЛЭТИ).
- `POST /login` — JWT.
- `GET /me`, `PATCH /me` — профиль (адрес дома, буфер времени, группа). Адрес геокодируется Яндексом.
- `POST /notification-tokens` — регистрация push-токена устройства.

### Schedule (`/api/schedule`)
- `GET /today` — таймлайн на сегодня + баннер «выходи в 08:12».
- `GET /day?date=YYYY-MM-DD` — день.
- `GET /week?week_start=YYYY-MM-DD` — обзор по дням, с переходами между корпусами.
- `POST /refresh` — принудительная подгрузка расписания группы (обычно делается фоном раз в 15 минут).

### Career (`/api/career`)
- `GET /feed` — релевантные мероприятия с бейджами `deadline_burning`, `is_online`, `has_prize`.
- `GET /events/{id}` — карточка.
- `POST /events/{id}/participation` — `status` ∈ `going|attended|skipped|planning`, `role` ∈ `participant|speaker|winner`.
- `POST /refresh` — синхронизация мероприятий из researchinspb.

### Portfolio (`/api/portfolio`)
- `GET /pdf` — скачать PDF со списком мероприятий, дат и ролей.

## Фоновые задачи

`app/tasks/scheduler.py` (APScheduler):

- Каждые `SCHEDULE_REFRESH_INTERVAL_MIN` минут — `refresh_all_schedules`. Сравнивает по fingerprint, отправляет push-уведомления «пара отменена» / «аудитория изменена».
- Каждую минуту — `push_leave_home_alerts`. Если до рассчитанного времени выхода ≤ 1 минуты, шлёт «пора выходить».
- Ежедневно в 04:00 — `refresh_all_events` (researchinspb).
- Ежедневно в 09:30 — `remind_deadlines` (за 3 и 1 день до дедлайна).

`app/services/notifications.py` — заглушка для push. Чтобы подключить реальный FCM/APNs, замени `_deliver`.

## Внешние API

| Назначение | Адрес |
|---|---|
| Расписание группы | `digital.etu.ru/api/schedule?group=...` |
| Траектория студента (специальность, дисциплины) | `digital.etu.ru/trajectories/api/students/{id}` |
| Геокодер Яндекса | `geocode-maps.yandex.ru/1.x` |
| Маршруты Яндекса | `api.routing.yandex.net/v2/route` |
| Мероприятия ЕПНиВШ | `researchinspb.ru/api/v1/public/event/` |

Если внешний API недоступен или ключи Яндекса не заданы, `YandexClient` использует haversine-оценку расстояния и средние скорости (пешком 5 км/ч, транспорт 20 км/ч), чтобы UI не ломался.

## Конфигурация (`.env`)

См. `.env.example`. Ключевые переменные:

- `DATABASE_URL` — по умолчанию SQLite.
- `YANDEX_GEOCODER_API_KEY`, `YANDEX_ROUTER_API_KEY`.
- `LEAVE_HOME_BUFFER_MINUTES` — запас времени поверх маршрута (по умолчанию 10).
- `DEADLINE_REMIND_DAYS` — за сколько дней напоминать (`3,1`).
- `SCHEDULE_REFRESH_INTERVAL_MIN` — частота поллинга расписания.
