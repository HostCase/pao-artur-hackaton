# Гайд по запуску «Студент СПб»

Руководство охватывает все части проекта на **Windows 10/11** — как через Docker Desktop, так и локально для разработки.

---

## Содержание

1. [Предварительные требования](#1-предварительные-требования)
2. [Клонирование и .env](#2-клонирование-и-env)
3. [Режимы запуска — обзор](#3-режимы-запуска--обзор)
4. [Docker Desktop — быстрый старт](#4-docker-desktop--быстрый-старт)
5. [Backend (Spring Boot / Kotlin)](#5-backend-spring-boot--kotlin)
6. [Frontend (React / Vite)](#6-frontend-react--vite)
7. [Mock-сервер (FastAPI)](#7-mock-сервер-fastapi)
8. [Telegram-бот (aiogram)](#8-telegram-бот-aiogram)
9. [Воркеры (Python / APScheduler)](#9-воркеры-python--apscheduler)
10. [Инфраструктура отдельно (Postgres + Redis)](#10-инфраструктура-отдельно-postgres--redis)
11. [Переменные окружения — полный список](#11-переменные-окружения--полный-список)
12. [Полезные команды Docker](#12-полезные-команды-docker)
13. [Частые ошибки и решения](#13-частые-ошибки-и-решения)

---

## 1. Предварительные требования

### Обязательно для всех режимов

| Инструмент | Версия | Где скачать |
|---|---|---|
| **Git** | любая актуальная | https://git-scm.com/download/win |
| **Docker Desktop** | 4.x+ | https://www.docker.com/products/docker-desktop/ |

> После установки Docker Desktop убедитесь, что в Settings → General включено **«Use WSL 2 based engine»** (рекомендуется) или Hyper-V. Перезагрузите ПК если просит.

### Дополнительно — для локальной разработки

| Инструмент | Версия | Зачем |
|---|---|---|
| **JDK 21** (Temurin/Eclipse) | 21 LTS | Backend (Spring Boot) |
| **Node.js** | 20 LTS или 22 | Frontend (React/Vite) |
| **Python** | 3.12 | Бот, воркеры, mock-сервер |
| **Poetry** | 1.8+ | Менеджер зависимостей Python (бот) |

Установка JDK 21 через winget:
```powershell
winget install EclipseAdoptium.Temurin.21.JDK
```

Установка Node.js через winget:
```powershell
winget install OpenJS.NodeJS.LTS
```

Установка Python 3.12 через winget:
```powershell
winget install Python.Python.3.12
```

Установка Poetry:
```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

---

## 2. Клонирование и .env

```powershell
git clone <url-репозитория>
cd pao-artur
```

Создайте файл `.env` на основе шаблона:

```powershell
copy .env.example .env
```

Откройте `.env` в любом редакторе и заполните **обязательные** поля:

```env
# Минимум для запуска с моком:
TELEGRAM_BOT_TOKEN=ваш_токен_от_@BotFather

# Для продакшена добавить:
JWT_SECRET=длинная_случайная_строка_минимум_32_символа
POSTGRES_PASSWORD=придумайте_пароль
```

Остальные значения по умолчанию подходят для локальной разработки.

---

## 3. Режимы запуска — обзор

```
┌─────────────────────────────────────────────────────────────────┐
│  Режим         │ Что поднимается          │ Для кого            │
├─────────────────────────────────────────────────────────────────┤
│  DEV (mock)    │ Postgres + Redis + Mock  │ FE / Android разраб.│
│  DEV (full)    │ Infra + Backend локально │ Backend разраб.     │
│  PROD (docker) │ Всё в контейнерах        │ Демо / CI           │
└─────────────────────────────────────────────────────────────────┘
```

В `docker-compose.yml` сервисы разбиты по **профилям**:

| Профиль | Что входит |
|---|---|
| *(нет профиля)* | `postgres`, `redis` — всегда |
| `dev` | `mock` |
| `prod` | `backend`, `frontend`, `bot` |
| `workers` | все воркеры (можно вместе с `prod`) |

---

## 4. Docker Desktop — быстрый старт

### 4.1 Режим разработки с mock-сервером

Поднимает базу, Redis и mock-сервер. Frontend и Android подключаются к `http://localhost:8001`.

```powershell
docker compose --profile dev up -d
```

Проверка:
```powershell
# Mock отвечает
curl http://localhost:8001/health

# Расписание (сценарий normal)
curl "http://localhost:8001/api/v1/schedule/today"

# Переключить сценарий
curl "http://localhost:8001/api/v1/schedule/today?scenario=transit"
curl "http://localhost:8001/api/v1/schedule/today?scenario=free"
```

### 4.2 Полный продакшен-стек

```powershell
docker compose --profile prod --profile workers up -d
```

Что будет доступно:

| Сервис | Адрес |
|---|---|
| Frontend (через Nginx) | http://localhost:80 |
| Backend REST API | http://localhost:8080 |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

### 4.3 Только воркеры (без остального)

```powershell
# Сначала должен работать backend
docker compose --profile workers up -d
```

### 4.4 Остановка и очистка

```powershell
# Остановить всё
docker compose down

# Остановить и удалить тома (УДАЛИТ данные БД!)
docker compose down -v

# Пересобрать образы после изменений в коде
docker compose build
docker compose --profile prod up -d
```

---

## 5. Backend (Spring Boot / Kotlin)

**Требует:** JDK 21, запущенные Postgres и Redis.

### 5.1 Запустить инфраструктуру

```powershell
docker compose up -d postgres redis
```

Дождитесь `healthy`:
```powershell
docker compose ps
```

### 5.2 Запустить backend

```powershell
cd backend

# Windows (PowerShell)
.\gradlew.bat bootRun

# Или через Gradle Wrapper в Git Bash
./gradlew bootRun
```

Backend поднимется на `http://localhost:8080`.

Flyway автоматически применит миграции при старте — таблицы создадутся сами.

### 5.3 Сборка JAR

```powershell
cd backend
.\gradlew.bat build -x test
# JAR будет в build\libs\
```

### 5.4 Запуск тестов

```powershell
cd backend

# Только unit-тесты (без Docker)
.\gradlew.bat test

# Все тесты включая интеграционные (нужен Docker для Testcontainers)
.\gradlew.bat test --info
```

### 5.5 Полезные эндпоинты backend

| Эндпоинт | Описание |
|---|---|
| `GET /actuator/health` | Статус сервиса |
| `GET /actuator/metrics` | Метрики |
| `GET /api/v1/schedule/today` | Расписание на сегодня |
| `GET /api/v1/events/recommended` | Топ-20 мероприятий |

### 5.6 Среда в IDE (IntelliJ IDEA)

1. File → Open → выбрать папку `backend`
2. IDE предложит импортировать Gradle проект — согласиться
3. В Run Configurations убедиться что JDK = 21
4. Запуск: `StudentSpbApplication.kt` → Run

---

## 6. Frontend (React / Vite)

**Требует:** Node.js 20+.

### 6.1 Установка зависимостей

```powershell
cd frontend
npm install
```

### 6.2 Режим разработки

По умолчанию Vite проксирует `/api` на `http://localhost:8001` (mock).

```powershell
npm run dev
```

Фронт откроется на `http://localhost:3000`.

Чтобы проксировать на реальный backend:

```powershell
$env:VITE_API_BASE_URL = "http://localhost:8080"
npm run dev
```

Или создайте файл `frontend/.env.local`:
```env
VITE_API_BASE_URL=http://localhost:8080
```

### 6.3 Продакшен-сборка

```powershell
cd frontend
npm run build
# Статика окажется в dist/
```

### 6.4 Превью продакшен-сборки

```powershell
npm run preview
# Откроется на http://localhost:4173
```

### 6.5 Тесты

```powershell
npm run test          # Vitest в watch-режиме
npm run test -- --run  # Один прогон без watch
```

### 6.6 Линтер

```powershell
npm run lint
```

---

## 7. Mock-сервер (FastAPI)

**Требует:** Python 3.12.

Mock-сервер нужен, чтобы FE и Android могли работать без настоящего backend.

### 7.1 Через Docker (рекомендуется)

```powershell
docker compose --profile dev up mock -d
```

Доступен на `http://localhost:8001`.

### 7.2 Локально

```powershell
cd mock
pip install -r requirements.txt
```

```powershell
# Из корня репозитория
python -m uvicorn mock.main:app --port 8001 --reload
```

### 7.3 Автодокументация API

После запуска откройте в браузере:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

### 7.4 Тестовые сценарии

Mock поддерживает три сценария расписания через query-параметр:

```powershell
# Обычный учебный день (3 пары)
curl "http://localhost:8001/api/v1/schedule/today?scenario=normal"

# Выходной / нет пар
curl "http://localhost:8001/api/v1/schedule/today?scenario=free"

# День с переходами между корпусами
curl "http://localhost:8001/api/v1/schedule/today?scenario=transit"
```

---

## 8. Telegram-бот (aiogram)

**Требует:** Python 3.12, Poetry, работающий backend или mock.

### 8.1 Получить токен бота

1. Открыть Telegram, найти `@BotFather`
2. Отправить `/newbot`, следовать инструкциям
3. Скопировать токен в `.env`: `TELEGRAM_BOT_TOKEN=ваш_токен`

### 8.2 Установка зависимостей

```powershell
cd bot
pip install -r requirements.txt
```

Или через Poetry:
```powershell
cd bot
poetry install
```

### 8.3 Настройка окружения бота

Бот читает `.env` из корня репозитория. Минимум:

```env
TELEGRAM_BOT_TOKEN=ваш_токен
BACKEND_URL=http://localhost:8001   # mock в dev, http://localhost:8080 в prod
```

### 8.4 Запуск

```powershell
# Из корня репозитория (pip)
python -m bot.main

# Через Poetry
cd bot
poetry run python main.py

# Через Docker
docker compose --profile prod up bot -d
```

### 8.5 Доступные команды бота

| Команда | Описание |
|---|---|
| `/start` | Приветствие и список команд |
| `/today` | Расписание на сегодня + время выхода |
| `/events` | Топ-5 мероприятий по специальности |
| `/notify_on` | Включить пуши об изменениях и времени выхода |
| `/notify_off` | Выключить пуши |
| `/help` | Справка |

---

## 9. Воркеры (Python / APScheduler)

**Требует:** Python 3.12, запущенные Postgres и Redis, доступный backend.

Каждый воркер — отдельный процесс/контейнер с cron внутри.

### 9.1 Установка зависимостей (общие для всех воркеров)

```powershell
cd workers
pip install -r requirements.txt
```

### 9.2 Запуск через Docker (рекомендуется)

```powershell
# Все воркеры
docker compose --profile workers up -d

# Конкретный воркер
docker compose up worker-schedule-sync -d
docker compose up worker-gtfs-importer -d
docker compose up worker-notify-departure -d
docker compose up worker-epsvsh-sync -d
docker compose up worker-deadline-notify -d
```

### 9.3 Локальный запуск воркеров

Перед запуском убедитесь что заданы переменные окружения:

```powershell
# PowerShell — задать для текущей сессии
$env:BACKEND_URL = "http://localhost:8080"
$env:REDIS_URL = "redis://localhost:6379/0"
$env:DATABASE_URL = "postgresql://studentspb:password@localhost:5432/studentspb"
$env:TELEGRAM_BOT_TOKEN = "ваш_токен"
$env:ETU_API_BASE = "https://digital.etu.ru/api"
$env:ACTIVE_GROUPS = "0304,0305,0306"
```

Запуск из корня репозитория:

```powershell
# Синхронизация расписания (каждые 15 мин)
python -m workers.schedule_sync.main

# Уведомления о выходе (каждые 5 мин)
python -m workers.notify_departure.main

# Импорт GTFS (каждую ночь в 03:00, сразу делает первый прогон)
python -m workers.gtfs_importer.main

# Синхронизация мероприятий ЕПНиВШ (каждые 6 часов)
python -m workers.epsvsh_sync.main

# Уведомления о дедлайнах (раз в день в 10:00)
python -m workers.deadline_notify.main
```

### 9.4 Описание воркеров

| Воркер | Расписание | Что делает |
|---|---|---|
| `schedule-sync` | каждые 15 мин | Тянет расписание из ЛЭТИ-API, при изменении публикует в Redis pub/sub |
| `notify-departure` | каждые 5 мин | Шлёт Telegram-пуш «выходи» подписанным пользователям |
| `gtfs-importer` | раз в сутки 03:00 | Скачивает GTFS feed (~10 МБ), парсит и грузит в `gtfs_*` таблицы |
| `epsvsh-sync` | каждые 6 часов | Синхронизирует мероприятия ЕПНиВШ |
| `deadline-notify` | раз в день 10:00 | Напоминает о дедлайнах регистрации на мероприятия |

---

## 10. Инфраструктура отдельно (Postgres + Redis)

Если разрабатываете backend или воркеры локально, нужна только инфраструктура:

```powershell
docker compose up -d postgres redis
```

### Подключение к Postgres через psql

```powershell
docker exec -it pao-artur-postgres-1 psql -U studentspb -d studentspb
```

Или через любой GUI-клиент (DBeaver, DataGrip):

```
Host:     localhost
Port:     5432
Database: studentspb
User:     studentspb
Password: password  (или из вашего .env)
```

### Подключение к Redis

```powershell
docker exec -it pao-artur-redis-1 redis-cli
```

Полезные команды Redis:
```
KEYS *                          # все ключи
GET schedule_hash:0304:w12      # хэш снапшота расписания группы 0304, неделя 12
SUBSCRIBE schedule:changes      # слушать события изменения расписания
```

---

## 11. Переменные окружения — полный список

Создайте `.env` в корне репозитория. Значения со звёздочкой `*` — обязательные для prod.

```env
# ── База данных ──────────────────────────────────────────────────
DATABASE_URL=postgresql://studentspb:password@postgres:5432/studentspb
POSTGRES_USER=studentspb
POSTGRES_PASSWORD=password          # * поменять в prod
POSTGRES_DB=studentspb

# ── Redis ────────────────────────────────────────────────────────
REDIS_URL=redis://redis:6379/0

# ── Безопасность ─────────────────────────────────────────────────
JWT_SECRET=dev-secret-change-in-production   # * поменять в prod (мин. 32 символа)

# ── API ЛЭТИ ─────────────────────────────────────────────────────
ETU_API_BASE=https://digital.etu.ru/api
ETU_TRAJ_API_BASE=https://digital.etu.ru/trajectories/api

# ── Внешние API ──────────────────────────────────────────────────
EPSVSH_API_BASE=https://researchinspb.ru/api/v1
GTFS_FEED_URL=https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/feed.zip
GTFS_RT_BASE=https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/realtime
GEOCODER_SPB_BASE=https://api.petersburg.ru/geocoder
DATA_GOV_SPB_TOKEN=                 # для библиотек СПб (Модуль 2)
KUDAGO_API_BASE=https://kudago.com/public-api/v1.4  # ⚠️ нестабильный

# ── Клиенты ──────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN=                 # * получить у @BotFather
FCM_SERVER_KEY=                     # для Android push-уведомлений

# ── Backend URL (для бота и воркеров) ────────────────────────────
BACKEND_URL=http://backend:8080     # в Docker
# BACKEND_URL=http://localhost:8080 # локальный backend
# BACKEND_URL=http://localhost:8001 # mock

# ── Воркеры ──────────────────────────────────────────────────────
ACTIVE_GROUPS=0304,0305,0306        # группы для schedule-sync
SCHEDULE_SYNC_INTERVAL=15           # интервал в минутах

# ── LLM (опционально, Волна 3) ───────────────────────────────────
LLM_PROVIDER=yagpt
LLM_API_KEY=
```

---

## 12. Полезные команды Docker

```powershell
# Посмотреть статус всех контейнеров
docker compose ps

# Логи конкретного сервиса (с -f для live-tail)
docker compose logs -f backend
docker compose logs -f worker-schedule-sync
docker compose logs -f mock

# Зайти внутрь контейнера
docker compose exec backend sh
docker compose exec mock bash

# Пересобрать только один образ
docker compose build backend
docker compose up -d backend --no-deps

# Удалить все образы проекта (освободить место)
docker compose down --rmi all

# Посмотреть использование ресурсов
docker stats
```

---

## 13. Частые ошибки и решения

### `docker: command not found` / Docker не запускается

Убедитесь что Docker Desktop запущен (иконка в трее). На Windows может потребоваться WSL 2:
```powershell
wsl --install
wsl --set-default-version 2
```

---

### `port is already allocated` (порт занят)

Найдите и остановите процесс:
```powershell
# Найти что занимает порт 8080
netstat -ano | findstr :8080

# Завершить процесс по PID
taskkill /PID <номер_pid> /F
```

Или измените порт в `docker-compose.yml`:
```yaml
ports:
  - "8082:8080"  # наружный:внутренний
```

---

### Backend: `FlywayException` / ошибка миграции

Postgres не успел подняться. Проверьте health:
```powershell
docker compose ps postgres
# Должно быть: healthy
```

Если нужно сбросить миграции (удалит все данные!):
```powershell
docker compose down -v
docker compose up -d postgres redis
```

---

### Frontend: `ENOENT` / `Cannot find module`

Удалите `node_modules` и переустановите:
```powershell
cd frontend
Remove-Item -Recurse -Force node_modules
npm install
```

---

### Python: `ModuleNotFoundError: No module named 'workers'`

Воркеры запускаются как пакет от корня репозитория. Убедитесь что:
- Вы находитесь в корне репозитория (там где `docker-compose.yml`)
- Переменная `PYTHONPATH` включает корень:

```powershell
$env:PYTHONPATH = "."
python -m workers.schedule_sync.main
```

---

### Бот: `TelegramUnauthorizedError` / `401 Unauthorized`

Неверный или не заданный `TELEGRAM_BOT_TOKEN`. Проверьте `.env` и убедитесь что бот не запущен в двух местах одновременно.

---

### Воркер `gtfs-importer` завис на скачивании

GTFS feed весит ~10 МБ. Таймаут установлен на 120 секунд. Если сеть медленная — это нормально. Логи покажут прогресс:
```powershell
docker compose logs -f worker-gtfs-importer
```

---

### `CORS error` в браузере

В режиме разработки фронт ходит через Vite proxy — CORS не нужен. Если работаете напрямую без Vite, убедитесь что `BACKEND_URL` правильный и backend запущен.

---

### Postgres не принимает подключения (`Connection refused`)

Контейнер поднялся, но сервер ещё инициализируется. Подождите 10–15 секунд и повторите. Команда для проверки:
```powershell
docker compose exec postgres pg_isready -U studentspb
```
