# «Студент СПб» — персональный ассистент студента ЛЭТИ

Сервис объединяет учёбу, карьеру и жизнь в городе в одном интерфейсе. Не просто показывает расписание — строит день студента целиком: пары, дорога, мероприятия, свободные окна.

---

## 📑 Содержание

1. [Команда и роли](#-команда-и-роли)
2. [Принцип параллельной работы](#-принцип-параллельной-работы)
3. [Технологический стек](#-технологический-стек)
4. [Статус API](#%EF%B8%8F-статус-api)
5. [Архитектура](#%EF%B8%8F-архитектура-системы)
6. [Схема БД](#%EF%B8%8F-схема-бд)
7. [Транспортный модуль (GTFS)](#-транспортный-модуль)
8. [Модуль 1: Умное расписание](#-модуль-1-умное-расписание-p0)
9. [Модуль 3: Карьерный трекер](#-модуль-3-карьерный-трекер-p0)
10. [Модуль 4: Предмет под микроскопом](#-модуль-4-предмет-под-микроскопом-p1)
11. [Модуль 2: Окно в расписании](#-модуль-2-окно-в-расписании-p2)
12. [Модуль 5: Вечер после учёбы](#-модуль-5-вечер-после-учёбы-p2)
13. [Roadmap](#-roadmap-и-распределение-работы)
14. [Кеш-стратегия](#%EF%B8%8F-кеш-стратегия)
15. [Переменные окружения](#-переменные-окружения)
16. [Тестирование](#-тестирование)
17. [Запуск локально](#-как-запустить-локально)
18. [Предупреждения](#%EF%B8%8F-важные-предупреждения)

---

## 👥 Команда и роли

| Кодовое имя | Кто | Что делает |
|---|---|---|
| **BC** — Backend Core | Kotlin/Java dev #1 (тимлид) | Spring Boot Gateway, БД, бизнес-логика модулей 1, 3, 4. Финальное слово по архитектуре. |
| **BI** — Backend Integrations | Kotlin/Java dev #2 (он же Android) | Клиенты к внешним API (ЛЭТИ, ЕПНиВШ, GTFS), модули 2, 5. Android-приложение. |
| **FE** — Frontend | React dev | Веб-приложение целиком: вёрстка, состояние, карты. |
| **VC1** — Vibecoder #1 | Любой язык, удобнее Python | **Telegram-бот** + **mock-сервер** + ИИ-обёртки. |
| **VC2** — Vibecoder #2 | Любой язык, удобнее Python | **Воркеры синхронизации** (cron-сервисы) + **парсеры данных** + DevOps-инфра (Docker, скрипты). |

---

## 🔀 Принцип параллельной работы

**Главная проблема разработки в команде:** Frontend и Android не могут начать, пока Backend не написал API. Это съедает первые 2 недели. Решаем так:

### День 1 — общая встреча команды

Все 5 человек садятся за одну доску (Notion / Miro / Excalidraw) и фиксируют **API-контракты** — точные JSON request/response для каждого эндпоинта (см. модули ниже). После этого:

```
┌─────────────────────────────────────────────────────────┐
│   Согласованные JSON-контракты (Source of Truth)         │
└──────────────────┬──────────────────────────────────────┘
                   │
       ┌───────────┴────────┬──────────────┬─────────────┐
       │                    │              │             │
       ▼                    ▼              ▼             ▼
┌──────────────┐    ┌──────────────┐  ┌─────────┐  ┌─────────┐
│      BC      │    │      VC1     │  │   FE    │  │   BI    │
│ Реализует    │    │ Поднимает    │  │ Делает  │  │ Делает  │
│ настоящий    │    │ MOCK-сервер  │  │ UI к    │  │ Android │
│ backend      │    │ с теми же    │  │ моку    │  │ к моку  │
│              │    │ контрактами  │  │         │  │         │
└──────────────┘    └──────────────┘  └─────────┘  └─────────┘
                                          │             │
                                          └──────┬──────┘
                                                 │
                                  Когда BC готов — переключают
                                  baseURL с mock на реальный
```

**Как только реальный backend появляется** (пусть даже с одним эндпоинтом) — клиенты переключают `baseURL` через env-переменную и работают с настоящим API. То есть **никто никого не ждёт**.

### Mock-сервер VC1 — критическая зависимость

Это первая задача VC1 на день 0. Mock-сервер — это маленький HTTP-сервер на Python (FastAPI или Flask) или Node.js (Express), который для каждого согласованного эндпоинта возвращает заранее заготовленный JSON. **Никакой логики, только статика и небольшая рандомизация.**

Пример:
```python
# bot/mock_server.py
from fastapi import FastAPI
app = FastAPI()

@app.get("/api/v1/schedule/today")
def today():
    return {
        "date": "2026-04-25",
        "lessons": [
            {"id": 1, "subject": "Матан", "time_start": "09:00", ...},
            ...
        ],
        "departure": {"leave_at": "08:12", "duration_min": 38, ...}
    }
```

Запускается одной командой `docker compose up mock`, фронт и Android коннектятся к нему по `http://localhost:8001`.

---

## 🧰 Технологический стек

### Backend Core (BC)
- **Язык:** Kotlin 2.x (или Java 21, если кому-то ближе — стиль команды решает тимлид)
- **Фреймворк:** Spring Boot 3.x
- **Сборка:** Gradle Kotlin DSL
- **БД:** PostgreSQL 16 + расширение **PostGIS** (геоданные)
- **ORM:** Spring Data JPA + jOOQ для сложных запросов с PostGIS
- **Кеш:** Redis 7 (Spring Cache abstraction)
- **Шедулинг:** Spring `@Scheduled` для лёгких задач, отдельные cron-контейнеры для тяжёлых
- **Миграции БД:** Flyway

### Backend Integrations (BI)
- Тот же Spring Boot, отдельный модуль `:integrations` в монорепе
- **HTTP-клиент к внешним API:** Spring WebClient (реактивный) или Retrofit
- **Резильентность:** Resilience4j (retry, circuit breaker, timeout)

### Android (BI)
- **Язык:** Kotlin
- **UI:** Jetpack Compose
- **HTTP:** Retrofit + OkHttp
- **Локальный кеш:** Room
- **Пуши:** Firebase Cloud Messaging (FCM)
- **DI:** Hilt

### Frontend Web (FE)
- **Язык:** TypeScript 5
- **Фреймворк:** React 18 + Vite
- **State:** TanStack Query (server state) + Zustand (UI state)
- **UI-кит:** shadcn/ui + TailwindCSS
- **Карты:** Leaflet + тайлы OpenStreetMap
- **Графы:** reactflow (для модуля 4)
- **Формы:** react-hook-form + zod

### Telegram-бот (VC1)
- **Язык:** Python 3.12
- **Библиотека:** aiogram 3
- Подключается к нашему backend по REST как обычный клиент

### Воркеры (VC2)
- **Язык:** Python 3.12
- **Библиотеки:** httpx, BeautifulSoup4, sqlalchemy, apscheduler
- Каждый воркер — отдельный Docker-контейнер с cron внутри

### Mock-сервер (VC1)
- **Язык:** Python 3.12 + FastAPI (можно и Express на Node)
- Поднимается из того же docker-compose

### DevOps
- **Контейнеризация:** Docker + Docker Compose (один репозиторий, монорепа)
- **Reverse proxy:** Nginx (TLS, раздача статики фронта)
- **CI/CD:** GitHub Actions (lint, test, build образов)

---

## 🗺️ Статус API

### ✅ Рабочие API (основной стек)

| API | URL | Роль |
|---|---|---|
| Расписание ЛЭТИ | `https://digital.etu.ru/api/docs-public/` | Основа модулей 1, 2, 5 |
| Траектории/дисциплины ЛЭТИ | `https://digital.etu.ru/trajectories/api/docs-public/` | Основа модулей 3, 4 |
| Мероприятия ЕПНиВШ | `https://researchinspb.ru/api/v1/public/event/` | Основа модуля 3 |
| **Транспорт СПб (GTFS)** | `https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs` | Замена сломанного portal 2271 |
| Геокодер СПб | `https://api.petersburg.ru/mainPortal/api_services/view/2223` | Адрес → координаты. Fallback: Nominatim (OSM) |
| Wi-Fi зоны СПб | `https://api.petersburg.ru/mainPortal/api_services/view/2212` | Модуль 2 (дополняет) |

### ⚠️ Проблемные API — низкий приоритет модулей, которые от них зависят

| API | Проблема | Что делать |
|---|---|---|
| **KudaGo (2199)** | Паспорт на api.petersburg.ru недоступен; публичный `kudago.com/public-api/v1.4/` работает нестабильно. | MVP без KudaGo. Если останется время — подключаем через публичный kudago.com. Иначе заглушки «скоро». |
| **Библиотеки СПб (2257)** | Это паспорт датасета, не API. Реальные данные на data.gov.spb.ru, требуют токена. Часы работы — свободной строкой, координат **часто нет**. | Базовый список с data.gov.spb.ru, координаты — геокодером, часы — скрапим `spblib.ru`. **Низкий приоритет.** |

### ℹ️ Не используем в MVP

| API | Причина |
|---|---|
| ПНВШ (2275) | Дублирует часть ЕПНиВШ |
| Аэрофотосъёмка (Я.Диск) | Декоративная фича на будущее |
| plan-viewer (digital.etu.ru) | Дублирует trajectories API |

---

## 🏗️ Архитектура системы

```
┌──────────────────────────────────────────────────────────────┐
│                       Клиенты                                 │
│   Telegram-бот (VC1)  │  Web (FE)  │  Android (BI)            │
└──────────┬────────────┴──────┬─────┴─────────┬────────────────┘
           │                   │               │
           └───────────────────┼───────────────┘
                               │
                        ┌──────▼───────┐
                        │ Nginx (TLS)  │
                        └──────┬───────┘
                               │
                  ┌────────────▼─────────────┐
                  │ Spring Boot Gateway (BC) │
                  │     REST + WebSocket     │
                  └──┬─────────────┬─────────┘
                     │             │
       ┌─────────────▼──┐       ┌──▼────────────┐
       │  PostgreSQL    │       │    Redis      │
       │  + PostGIS     │       │  (кеш, TTL)   │
       └────────────────┘       └───────────────┘
                     ▲             ▲
                     │             │
      ┌──────────────┴─────────────┴──────────────┐
      │      Воркеры (VC2, Python, cron)           │
      │  schedule-sync │ epsvsh-sync │ gtfs-import │
      │  notify-departure │ notify-changes         │
      │  libraries-scraper │ deadline-notify       │
      └──┬────────┬────────┬────────┬──────────────┘
         │        │        │        │
   ┌─────▼─┐ ┌────▼───┐ ┌──▼───┐ ┌──▼──────┐
   │ ЛЭТИ  │ │ ЕПНиВШ │ │ GTFS │ │ Geo+OSM │
   │  API  │ │  API   │ │ feed │ │Overpass │
   └───────┘ └────────┘ └──────┘ └─────────┘
```

**Принцип:** внешние API не должны быть SPOF. Всё, что можно — кешируется. При недоступности источника клиент отдаёт данные из Redis/PostgreSQL.

---

## 🗃️ Схема БД

```sql
-- Пользователи
users(id, telegram_id, email, group_number, home_address, home_coords POINT, onboarded_at)

-- Структура вуза (кеш)
buildings(id, name, address, coords POINT)
groups(id, number, faculty, program_id)
programs(id, code, name, direction)

-- Учебные планы
disciplines(id, program_id, name, semester, hours_total, hours_lect, hours_pract,
            control_form, is_elective, competencies JSONB)

-- Расписание (горячий кеш)
lessons(id, group_id, week_num, weekday, time_start, time_end,
        subject, teacher, room, building_id, fetched_at)

-- Мероприятия ЕПНиВШ
events_research(id, external_id, title, organizer, event_type, format,
                reg_start, reg_end, starts_at, ends_at, coords POINT,
                members_statuses JSONB, raw JSONB)

-- Участие пользователя
user_events(user_id, event_id, status, role, created_at)

-- Транспорт GTFS
gtfs_stops(stop_id, name, coords POINT)
gtfs_routes(route_id, short_name, long_name, transport_type)
gtfs_stop_times(trip_id, stop_id, arrival_time, departure_time, stop_sequence)
gtfs_trips(trip_id, route_id, service_id)
gtfs_calendar(service_id, days_mask, start_date, end_date)

-- Wi-Fi и библиотеки
wifi_spots(id, address, coords POINT, provider)
libraries(id, name, address, coords POINT, hours_raw TEXT, hours_parsed JSONB, csb_id)
```

Все координаты — `POINT` с индексом `GIST` (PostGIS).

---

## 🚚 Транспортный модуль

Поскольку portal 2271 нерабочий, используем **GTFS от orgp.spb.ru**.

### Источник данных
```
GET https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/feed.zip
```

Скачивается ежедневно воркером `gtfs-importer` (VC2) → распаковывается → загружается в `gtfs_*` таблицы.

### Реалтайм
```
GET /Portal/transport/internalapi/gtfs/realtime/vehicle?transport=bus,tram,trolley&bbox=...
GET /Portal/transport/internalapi/gtfs/realtime/stopforecast?stopId={id}
```

### Построение маршрута в MVP

Упрощённо, без пересадок:
1. От точки A и B находим ближайшие остановки (PostGIS `ST_DWithin`).
2. Ищем `trip_id`, проходящий через обе в нужной последовательности.
3. Берём `arrival_time` на остановке назначения.
4. Время = пешком до A + ехать + пешком от B.
5. Не нашли → fallback на 2ГИС Router API или OSRM (пешком).

Пересадки — в волне 3 через self-hosted **OpenTripPlanner**.

Готовая обёртка: [`borapop/orgp`](https://github.com/borapop/orgp) на Python.

---

## 🎓 Модуль 1: «Умное расписание» (P0)

### Что это для пользователя

> «Я не хочу опаздывать на пары. Я не хочу узнавать в дороге, что аудиторию перенесли. Я не хочу каждое утро гадать, во сколько выходить.»

Модуль показывает **сегодняшнее расписание** и автоматически подсказывает время выхода из дома с учётом транспорта в реальном времени. Если пара отменена или перенесена — мгновенный пуш. Если между парами переход в другой корпус — сразу видно сколько идти.

### Эндпоинты и JSON-контракты

#### `GET /api/v1/schedule/today`
Расписание на сегодня + расчёт времени выхода для первой пары.

**Headers:** `Authorization: Bearer <jwt>`

**Response 200:**
```json
{
  "date": "2026-04-25",
  "lessons": [
    {
      "id": 1024,
      "time_start": "09:00",
      "time_end": "10:30",
      "subject": "Математический анализ",
      "type": "лекция",
      "teacher": "Иванов И.И.",
      "room": "5212",
      "building": {
        "id": 5,
        "name": "5 корпус",
        "address": "ул. Профессора Попова, 5",
        "coords": {"lat": 59.9726, "lon": 30.3172}
      },
      "transition_from_prev": null
    },
    {
      "id": 1025,
      "time_start": "10:50",
      "time_end": "12:20",
      "subject": "Физика",
      "type": "практика",
      "teacher": "Петров П.П.",
      "room": "3104",
      "building": {"id": 3, "name": "3 корпус", "address": "...", "coords": {...}},
      "transition_from_prev": {
        "duration_min": 8,
        "mode": "walking",
        "warning": null
      }
    }
  ],
  "departure": {
    "leave_at": "08:12",
    "arrive_by": "08:50",
    "duration_min": 38,
    "legs": [
      {"mode": "walking", "from": "Дом", "to": "Остановка Х", "duration_min": 5},
      {"mode": "bus", "route": "191", "from": "Остановка Х", "to": "Остановка У", "duration_min": 18},
      {"mode": "metro", "route": "M2", "from": "Технологический ин-т", "to": "Петроградская", "duration_min": 10},
      {"mode": "walking", "from": "Петроградская", "to": "5 корпус", "duration_min": 5}
    ]
  }
}
```

**Response 304** — `If-None-Match` совпадает (расписание не менялось).

#### `GET /api/v1/schedule/week?n=12`
Неделя (по номеру). Возвращает массив `lessons` без расчёта departure.

**Response 200:**
```json
{
  "week_num": 12,
  "days": {
    "monday": [ /* lessons */ ],
    "tuesday": [ /* lessons */ ],
    ...
  }
}
```

#### `POST /api/v1/schedule/subscribe`
Подписка на пуши.

**Request:**
```json
{
  "channels": ["telegram", "fcm"],
  "fcm_token": "abc123...",
  "notify_departure": true,
  "notify_changes": true,
  "departure_buffer_min": 10
}
```

**Response 200:** `{"subscribed": true}`

### Что делает каждый разработчик

| Разработчик | Задача | Артефакт |
|---|---|---|
| **BC** | Контроллер `ScheduleController`, сервис `ScheduleService`, JPA-репозиторий `LessonRepository`. Логика «склейки» расписания с departure. | `schedule/*.kt`, миграция Flyway для `lessons` |
| **BC** | WebSocket-канал `/ws/schedule` для пуша изменений в открытое веб-приложение. | `WebSocketConfig` |
| **BI** | Клиент Retrofit к `digital.etu.ru/api/schedule`. Маппинг внешнего DTO → нашего `LessonEntity`. | `EtuScheduleClient.kt`, `EtuScheduleMapper.kt` |
| **BI** | Сервис `RoutingService` поверх GTFS-таблиц + OSRM для пешеходки. Метод `route(from, to, arriveBy)`. | `routing/*.kt` |
| **BI** | Android-экран «Сегодня» (Compose): список пар + карточка departure. | `screens/TodayScreen.kt` |
| **FE** | Страница `/today`: список пар с таймлайном, баннер departure, индикатор переходов. Использует TanStack Query, polling раз в минуту. | `pages/Today.tsx` |
| **VC1** | Mock-сервер: эндпоинт `/api/v1/schedule/today` возвращает заготовленный JSON (3 варианта: «свободный день», «обычный день», «день с переходом»). | `mock/routes/schedule.py` |
| **VC1** | Telegram-бот: команда `/today` форматирует расписание в Markdown-сообщение. Команда `/notify_on` подписывает на пуши через бэк. | `bot/handlers/schedule.py` |
| **VC2** | Воркер `schedule-sync` (Python + APScheduler): каждые 15 мин дёргает ЛЭТИ-API, кладёт через REST в наш бэк (`POST /internal/schedule/upsert`). При расхождении со старым снапшотом — публикует событие в Redis pub/sub. | `workers/schedule_sync/main.py` |
| **VC2** | Воркер `notify-departure`: каждые 5 мин читает подписки, для каждого пользователя считает «нужно ли пушить выход» через REST `GET /internal/users/{id}/next-departure`, шлёт пуш через Telegram Bot API или FCM. | `workers/notify_departure/main.py` |
| **VC2** | Воркер `gtfs-importer`: раз в сутки качает `feed.zip`, парсит CSV, грузит в `gtfs_*`. Использует `borapop/orgp`. | `workers/gtfs_importer/main.py` |

---

## 💼 Модуль 3: «Карьерный трекер» (P0)

### Что это для пользователя

> «Я хочу прокачать резюме, но не знаю где. Я не слежу за конференциями, потому что их 200 в год и большинство мне не подходят. Я хочу, чтобы мне приносили только релевантные.»

Модуль раз в день показывает **топ-20 мероприятий ЕПНиВШ**, отфильтрованных под направление и текущие дисциплины. Можно отметить «иду» — мероприятие сохранится в портфолио. В конце семестра — кнопка «Скачать PDF портфолио» с шапкой ЛЭТИ для ИТР, грантов, стипендий.

### Эндпоинты и JSON-контракты

#### `GET /api/v1/events/recommended?limit=20`
Топ-N релевантных событий для пользователя.

**Response 200:**
```json
{
  "items": [
    {
      "id": 312,
      "title": "Конференция «Молодёжь и наука»",
      "type": "конференция",
      "format": "offline",
      "starts_at": "2026-05-12T10:00:00+03:00",
      "ends_at": "2026-05-13T18:00:00+03:00",
      "registration": {
        "starts_at": "2026-04-01T00:00:00+03:00",
        "ends_at": "2026-05-01T23:59:59+03:00",
        "is_open": true,
        "days_left": 6
      },
      "organizer": "СПбГЭТУ ЛЭТИ",
      "location": {
        "address": "ул. Профессора Попова, 5",
        "coords": {"lat": 59.9726, "lon": 30.3172}
      },
      "score": 8.4,
      "match_reasons": ["Программная инженерия", "ML"],
      "user_status": "none"
    }
  ],
  "total": 20
}
```

#### `GET /api/v1/events/{id}`
Полная карточка события.

**Response 200:** все поля из `events_research` + поле `description` + ссылки на сайт/соцсети организатора.

#### `POST /api/v1/events/{id}/attend`
Отметить участие.

**Request:**
```json
{
  "status": "going" | "attended" | "skipped",
  "role": "participant" | "speaker" | "winner" | null,
  "comment": "Доклад: нейросети для распознавания эмоций"
}
```

**Response 200:** `{"saved": true}`

#### `GET /api/v1/portfolio.pdf`
Портфолио в PDF.

**Response:** `application/pdf`, бинарь.

### Что делает каждый разработчик

| Разработчик | Задача | Артефакт |
|---|---|---|
| **BC** | Контроллер `EventsController`, сервис `EventsService`, скорер релевантности. | `events/*.kt` |
| **BC** | Сервис `PortfolioService` — генерация PDF через **OpenPDF**. Шаблон с шапкой ЛЭТИ, ФИО, списком мероприятий. | `portfolio/*.kt` |
| **BC** | Профиль студента: при первом логине получить группу → дёрнуть `digital.etu.ru/trajectories/api/plans?group=` → распарсить компетенции и дисциплины → сохранить как `keywords` для скорера. | `profile/*.kt` |
| **BI** | Клиент к `researchinspb.ru/api/v1/public/event/`. Пагинация (20/стр, ~10 страниц). Маппинг в нашу модель. | `EpsvshClient.kt`, `EpsvshMapper.kt` |
| **BI** | Клиент к `digital.etu.ru/trajectories/api`. | `EtuTrajectoriesClient.kt` |
| **BI** | Android-экран «Карьера»: лента карточек, фильтры (формат, тип, дедлайн), кнопка «иду». Экран «Портфолио». | `screens/CareerScreen.kt` |
| **FE** | Страница `/career`: лента событий с фильтрами, бейдж «дедлайн через N дней», карточка события в модалке, кнопка «скачать портфолио». | `pages/Career.tsx` |
| **VC1** | Mock-сервер: эндпоинты `/events/recommended` (50 заготовленных событий с разными score), `/events/{id}/attend`, `/portfolio.pdf` (заглушка-PDF). | `mock/routes/events.py` |
| **VC1** | Telegram-бот: команды `/events` (топ-5), `/event_<id>` (карточка), `/attend_<id>`, `/portfolio` (присылает PDF файлом). | `bot/handlers/events.py` |
| **VC1** | (Волна 2) ИИ-улучшение скорера: вместо ключевых слов считает эмбеддинги дисциплин и событий через YaGPT/локальную модель, складывает в pgvector. | `ml/embeddings.py` |
| **VC2** | Воркер `epsvsh-sync`: каждые 6 часов опрашивает `researchinspb.ru/api/v1/public/event/`, складывает в БД через REST `POST /internal/events/upsert`. | `workers/epsvsh_sync/main.py` |
| **VC2** | Воркер `deadline-notify`: раз в день в 10:00 находит события с `days_left in [3, 1]` для подписанных пользователей и шлёт пуши. | `workers/deadline_notify/main.py` |

---

## 📖 Модуль 4: «Предмет под микроскопом» (P1)

### Что это для пользователя

> «Я не понимаю, какие предметы у меня будут на 3 курсе. Я не знаю, какой электив выбрать. Я не вижу, как связаны мат.анализ-1 и теорвер.»

Модуль показывает **полный учебный план специальности** в виде интерактивного графа. Видно: какие дисциплины ждут, сколько часов, форма контроля, какие компетенции формирует. Сравнение элективов рядом в таблице.

### Эндпоинты и JSON-контракты

#### `GET /api/v1/programs/{id}`
Полный план программы.

**Response 200:**
```json
{
  "id": 42,
  "code": "09.03.04",
  "name": "Программная инженерия",
  "direction": "Информатика и вычислительная техника",
  "duration_years": 4,
  "disciplines": [
    {
      "id": 101,
      "code": "Б1.О.1",
      "name": "Математический анализ 1",
      "semester": 1,
      "hours_total": 144,
      "hours_lect": 36,
      "hours_pract": 36,
      "hours_self": 72,
      "control_form": "экзамен",
      "is_elective": false,
      "competencies": ["ОПК-1"]
    }
  ]
}
```

#### `GET /api/v1/programs/{id}/graph`
DAG-граф связей дисциплин.

**Response 200:**
```json
{
  "nodes": [
    {"id": 101, "label": "Мат.анализ 1", "semester": 1, "is_elective": false}
  ],
  "edges": [
    {"from": 101, "to": 102, "type": "prerequisite", "reason": "общий корень в названии"}
  ]
}
```

#### `GET /api/v1/programs/{id}/electives?semester=5`
Сравнение элективов одного семестра.

**Response 200:** массив дисциплин с `is_elective=true` и доп. полями: `students_chose_pct`, `avg_grade`, `linked_to` (за какие предыдущие дисциплины «зацепляется»).

### Что делает каждый разработчик

| Разработчик | Задача | Артефакт |
|---|---|---|
| **BC** | Контроллер `ProgramsController`, сервис `ProgramsService`. | `programs/*.kt` |
| **BC** | Алгоритм построения DAG: эвристика по корням слов (стемминг русского — `LuceneRussianStemmer`) + по пересечению `competencies`. | `programs/GraphBuilder.kt` |
| **BI** | Клиент `EtuTrajectoriesClient.programs(programId)`. Маппинг в наши таблицы. | расширение `EtuTrajectoriesClient.kt` |
| **BI** | Android-экран «План обучения»: таймлайн по семестрам, тап на дисциплину → детали. Граф откладываем на потом — на мобилке неудобен. | `screens/ProgramScreen.kt` |
| **FE** | Страница `/program`: таймлайн семестров слева, **граф reactflow** справа, нижняя панель — детали выбранной дисциплины. | `pages/Program.tsx` |
| **FE** | Страница `/program/electives` — таблица сравнения. | `pages/Electives.tsx` |
| **VC1** | Mock-сервер: эндпоинты с заготовленным планом «09.03.04». | `mock/routes/programs.py` |
| **VC2** | Скрипт `import-programs.py` — разовый импорт программ из API ЛЭТИ в нашу БД. Запускается вручную раз в семестр. | `scripts/import_programs.py` |

---

## ☕ Модуль 2: «Окно в расписании» (P2)

### Что это для пользователя

> «У меня окно 3 часа между парами. Я не хочу болтаться в ЛЭТИ. Покажи, куда сходить рядом — библиотека / кафе с Wi-Fi / выставка — чтобы успеть вернуться.»

Модуль детектит окна > 2 часов в расписании дня и предлагает варианты: библиотеки, Wi-Fi-точки, ближайшие события KudaGo. Каждый вариант — с временем в пути туда-обратно.

### ⚠️ Зависит от проблемных API → реализуется в волне 3.

### Эндпоинты и JSON-контракты

#### `GET /api/v1/window/today`
Возвращает все окна > 2 ч и кандидатов на каждое.

**Response 200:**
```json
{
  "windows": [
    {
      "starts_at": "2026-04-25T12:20:00+03:00",
      "ends_at": "2026-04-25T15:50:00+03:00",
      "duration_min": 210,
      "from_building": {"id": 5, "name": "5 корпус", "coords": {...}},
      "to_building": {"id": 3, "name": "3 корпус", "coords": {...}},
      "candidates": [
        {
          "type": "library",
          "id": 17,
          "title": "Библиотека Маяковского",
          "address": "...",
          "coords": {...},
          "travel_min_to": 12,
          "travel_min_back": 14,
          "useful_min": 174,
          "open_until": "20:00"
        },
        {"type": "wifi_spot", "id": 308, "title": "Кафе Surf Coffee", ...},
        {"type": "kudago_event", "id": 9912, "title": "Лекция «...»", "starts_at": "...", ...}
      ]
    }
  ]
}
```

### Что делает каждый разработчик

| Разработчик | Задача |
|---|---|
| **BI** | Контроллер `WindowController`, сервис `WindowService` (детект окон + параллельные запросы к источникам через `kotlinx.coroutines.async`). |
| **BI** | Android-экран «Окно». |
| **FE** | Страница `/window` со списком вариантов и картой. |
| **VC1** | Mock-сервер с заготовленными окнами. |
| **VC1** | Telegram: команда `/window`. |
| **VC2** | Воркер `libraries-scraper`: парсит `spblib.ru` (BeautifulSoup), достаёт часы работы для каждой библиотеки, нормализует в JSON. Падает мягко, если страница не открылась. |
| **VC2** | Воркер `wifi-import`: тянет данные WiFi с api.petersburg.ru (2212), грузит в `wifi_spots`. |
| **VC2** | Регулярка-парсер часов работы (на тех библиотеках, где скрапер не сработал) — отдельная функция, тестируется на 50+ примерах. |

---

## 🌃 Модуль 5: «Вечер после учёбы» (P2)

### Что это для пользователя

> «Хочу провести вечер интересно, но дёшево. Покажи что есть рядом с моей последней парой, чтобы не ехать через весь город.»

Модуль предлагает афишу на вечер: фильтр «бесплатно / до 500 ₽ / студенческая цена», маршрут от последней пары. Групповой режим — голосование в Telegram.

### ⚠️ Критически зависит от KudaGo → волна 3, fallback на OSM.

### Эндпоинты и JSON-контракты

#### `GET /api/v1/evening/today?max_price=500`
**Response 200:**
```json
{
  "departure_from": {"building_id": 5, "time": "18:00"},
  "events": [
    {
      "id": "k_4421",
      "source": "kudago",
      "title": "Концерт ...",
      "starts_at": "2026-04-25T20:00:00+03:00",
      "place": {"name": "Эрарта", "address": "...", "coords": {...}},
      "price_min": 0,
      "price_max": 500,
      "is_free": false,
      "travel_min": 27
    }
  ]
}
```

#### `POST /api/v1/evening/group/{groupChatId}/poll`
Создать опрос по событиям в группе.

### Что делает каждый разработчик

| Разработчик | Задача |
|---|---|
| **BI** | `EveningController`, `EveningService`. Интеграция с KudaGo через `KudaGoClient` с graceful degradation на OSM Overpass. |
| **BI** | Android-экран «Вечер». |
| **FE** | Страница `/evening`. |
| **VC1** | Telegram: групповой режим с inline-голосованием (`InlineKeyboardButton`, callback_data `vote:event_id`). |
| **VC1** | Mock-сервер с заготовленными вечерами. |
| **VC2** | Воркер `kudago-sync` (если KudaGo заработает) — раз в час тянет события на ближайшие 24 часа. |

---

## 🧠 ИИ-слой (опционально, волна 3)

Не модуль, а фоновый оркестратор. Python-воркер, обращается к LLM (YaGPT / GigaChat / OpenAI).

Две фичи:
1. «Умный совет» — пуш с рекомендацией («у тебя окно, рядом интересная лекция»).
2. «Прогноз сложности недели».

**Owner:** VC1.

---

## 📅 Roadmap и распределение работы

### Спринт 0 (1 неделя) — подготовка к параллельной работе

| День | BC | BI | FE | VC1 | VC2 |
|---|---|---|---|---|---|
| 1 | Встреча по контрактам | Встреча | Встреча | Встреча | Встреча |
| 1–2 | Скелет Spring Boot, Postgres, Redis, Flyway | Изучает Swagger ЛЭТИ, ЕПНиВШ | Скелет React+Vite, роутинг | **Mock-сервер** на FastAPI с эндпоинтами всех модулей | Docker Compose с Postgres, Redis, mock, nginx |
| 3–5 | Базовая авторизация (JWT), `users`, `groups`, `programs` миграции | Retrofit-клиенты для ЛЭТИ schedule + trajectories | shadcn/ui, лэйаут, страница логина | Telegram-бот «Hello» + `/login` через REST | Воркер `gtfs-importer` качает feed.zip и грузит в Postgres |
| 5 | **Демо команде:** все компоненты собираются, фронт ходит в mock | | | | |

### Спринт 1–2 (2 недели) — Модуль 1

| Дорожка | BC | BI | FE | VC1 | VC2 |
|---|---|---|---|---|---|
| Бэк | `/schedule/today`, `/schedule/week`, `/schedule/subscribe` | `RoutingService` (GTFS-роутинг) + `EtuScheduleClient` | — | Доп. сценарии в моке | — |
| Воркеры | — | — | — | — | `schedule-sync`, `notify-departure`, `notify-changes` |
| Клиенты | — | Android: экран «Сегодня» | Страница `/today` | Бот: `/today`, `/notify_on` | — |

### Спринт 3–4 (2 недели) — Модуль 3 + полировка

| Дорожка | BC | BI | FE | VC1 | VC2 |
|---|---|---|---|---|---|
| Бэк | `/events/*`, скорер, PDF-портфолио | `EpsvshClient`, `EtuTrajectoriesClient` | — | — | `epsvsh-sync`, `deadline-notify` |
| Клиенты | — | Android: экран «Карьера» + «Портфолио» | Страница `/career` | Бот: `/events`, `/event_<id>`, `/attend`, `/portfolio` | — |
| Финал | **Демо MVP внутри ЛЭТИ — профком + 50 студентов** | | | | |

### Спринт 5–6 (2 недели) — Модуль 4

| Дорожка | BC | BI | FE | VC1 | VC2 |
|---|---|---|---|---|---|
| Бэк | `/programs/*`, `GraphBuilder` | расширение `EtuTrajectoriesClient` | — | — | `import-programs` (разовый) |
| Клиенты | — | Android: экран «План» (без графа) | Страница `/program` с reactflow | Бот: `/program` (короткая сводка) | — |
| ИИ | — | — | — | Эмбеддинги для скорера событий | — |

### Спринт 7+ — Волна 3 (Модули 2, 5, ИИ)

- BI: модули 2 и 5 + KudaGo/OSM-fallback
- FE: страницы `/window`, `/evening`
- VC1: групповой режим в боте, ИИ-советы
- VC2: `libraries-scraper`, `kudago-sync` (если заработает)
- BI: переход на OpenTripPlanner для маршрутов с пересадками
- BI: публикация Android в RuStore

---

## 🗄️ Кеш-стратегия

| Данные | Частота обновления | Хранилище |
|---|---|---|
| Структура вуза (корпуса, группы) | onboarding + раз в семестр | PostgreSQL |
| Учебные планы | раз в семестр (ручной триггер) | PostgreSQL |
| Расписание группы | каждые 15 мин | Redis (TTL 15m) + PG |
| Мероприятия ЕПНиВШ | каждые 6 часов | PostgreSQL + FTS-индекс |
| GTFS feed | раз в сутки | PostgreSQL |
| GTFS realtime (позиции, прогнозы) | по запросу, TTL 60s | Redis |
| События KudaGo ⚠️ | по запросу, TTL 1 час | Redis |
| Координаты (геокодер) | навсегда | PostgreSQL |
| Библиотеки/Wi-Fi ⚠️ | раз в неделю | PostgreSQL |

---

## 🔒 Переменные окружения

Все секреты — через `.env` (не коммитить!), в проде — через Docker secrets.

```
# Backend
DATABASE_URL=postgresql://user:pass@postgres:5432/studentspb
REDIS_URL=redis://redis:6379/0
JWT_SECRET=xxx

# Внешние API
ETU_API_BASE=https://digital.etu.ru/api
ETU_TRAJ_API_BASE=https://digital.etu.ru/trajectories/api
EPSVSH_API_BASE=https://researchinspb.ru/api/v1
GTFS_FEED_URL=https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/feed.zip
GTFS_RT_BASE=https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/realtime
GEOCODER_SPB_BASE=https://api.petersburg.ru/...
DATA_GOV_SPB_TOKEN=xxx                            # для библиотек
KUDAGO_API_BASE=https://kudago.com/public-api/v1.4    # ⚠️ нестабильный

# Клиенты
TELEGRAM_BOT_TOKEN=xxx
FCM_SERVER_KEY=xxx
OSRM_BASE=http://osrm:5000

# Mock vs Real
API_BASE_URL=http://localhost:8001    # на этапе разработки — mock
# API_BASE_URL=http://backend:8080    # боевой backend

# LLM (опционально)
LLM_PROVIDER=yagpt
LLM_API_KEY=xxx
```

---

## 🧪 Тестирование

| Уровень | Инструмент |
|---|---|
| Backend unit | JUnit 5 + MockK |
| Backend integration | Testcontainers (Postgres, Redis) |
| Android | JUnit + Espresso |
| Web | Vitest + Playwright |
| Контрактные с внешними API | WireMock — сценарии «упал / отвечает мусором / задержка» |

**Правило:** каждый внешний API обёрнут в интерфейс + fake-реализацию. Это позволяет FE и Android работать без зависимости от реальных апстримов.

---

## 🚀 Как запустить локально

```bash
git clone <repo>
cd student-spb
cp .env.example .env

# Поднять инфру + mock
docker compose up -d postgres redis mock

# Backend
./gradlew :backend:bootRun

# Frontend
cd frontend && pnpm install && pnpm dev

# Telegram-бот
cd bot && poetry install && poetry run python bot.py

# Воркеры
docker compose up -d schedule-sync gtfs-importer epsvsh-sync
```

Чтобы FE/Android работали с моком вместо настоящего бэка:
```
API_BASE_URL=http://localhost:8001  # mock VC1
```

---

## ⚠️ Важные предупреждения

1. **Не дёргайте внешние API из UI напрямую.** Всё через наш backend с кешем. Иначе ЛЭТИ-API забанит наш продакшен-IP.
2. **GTFS-zip весит ~10 МБ** — не скачиваем при каждом запросе, только воркером раз в сутки.
3. **KudaGo** может отдавать 500 — модули 2 и 5 **обязательно с graceful degradation**.
4. **API 2257 (библиотеки)** отдаёт часы работы строкой — регулярка-парсер должен падать мягко.
5. **Геокодер СПб** имеет лимиты — все уже загеокоженные адреса кешим в БД навсегда.
6. **Расписание ЛЭТИ** может обновляться задним числом — пуш «изменения» сравнивает снапшоты, а не таймстампы.
7. **Контракты — священны.** Если кто-то меняет JSON эндпоинта — пишет в общий чат **до** мержа PR. Это ломает всех клиентов.

---

## 📚 Ссылки

- [Swagger ЛЭТИ — расписание](https://digital.etu.ru/api/docs-public/)
- [Swagger ЛЭТИ — траектории](https://digital.etu.ru/trajectories/api/docs-public/)
- [API мероприятий ЕПНиВШ](https://researchinspb.ru/api/v1/public/event/)
- [GTFS СПб — портал](https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs)
- [Портал открытых данных СПб](https://data.gov.spb.ru/)
- [Хабр: GTFS по-русски](https://habr.com/ru/articles/1008224/)
- [borapop/orgp — Python-обёртка GTFS СПб](https://github.com/borapop/orgp)
