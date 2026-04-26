# ЕТУ Помощник

Веб-приложение для студентов СПбГЭТУ «ЛЭТИ»: умное расписание, карьерный трекер, поиск мест в окнах между парами и подсказки маршрутов.

Backend (FastAPI) синхронизируется с `digital.etu.ru`, считает время выхода через Яндекс Карты, рассылает push-уведомления об отмене пар и собирает мероприятия из нескольких источников. Frontend (React + Vite) даёт быстрый адаптивный UI с десктопным и мобильным лейаутами.

---

## Содержание

- [Возможности](#возможности)
- [Стек](#стек)
- [Структура проекта](#структура-проекта)
- [Запуск](#запуск)
- [Переменные окружения](#переменные-окружения)
- [API](#api)
- [Фоновые задачи](#фоновые-задачи)
- [Внешние интеграции](#внешние-интеграции)
- [База данных](#база-данных)
- [Страницы фронтенда](#страницы-фронтенда)
- [Разработка](#разработка)

---

## Возможности

### Расписание
- День / неделя по группе ЛЭТИ из `digital.etu.ru`
- Время перехода между корпусами (маршруты Яндекса)
- Баннер «выходи в 08:12» с учётом адреса дома и буфера времени
- Карточки «Дорога в вуз» и «Дорога домой» с временем в пути и ссылкой на Яндекс.Карты
- Push-уведомления при отмене пары, смене аудитории, времени выйти из дома
- Принудительное обновление по кнопке

### Карьера
- Лента мероприятий из ResearchInSPB, KudaGo, Timepad, ETU Trajectories
- Фильтры: онлайн/офлайн, IT-направление, призовой фонд, горящий дедлайн
- Группировка по статусу участия: `planning | going | attended | skipped`
- Роль студента: `participant | speaker | winner`
- Напоминания о дедлайнах за 3 и 1 день

### Окна между парами
- Свободные окна расписания + кандидаты рядом с корпусом следующей пары
- Источники: библиотеки СПб, точки Wi-Fi, события KudaGo
- Расчёт «полезных» минут с учётом времени дороги туда-обратно

### Места
- Кафе, библиотеки, точки Wi-Fi и др. через 2GIS
- Сортировка по расстоянию от заданной точки
- Фильтр по наличию Wi-Fi

### Профиль
- Адрес дома (геокодинг через Яндекс или хардкод-таблицу общежитий ЛЭТИ)
- Буфер времени выхода
- Группа / специальность / траектория

### Портфолио
- PDF со списком посещённых мероприятий, дат и ролей (ReportLab)

---

## Стек

### Backend
- **FastAPI 0.115** + **Uvicorn**
- **SQLAlchemy 2.0** (SQLite по умолчанию, `DATABASE_URL` для Postgres и др.)
- **Pydantic 2** + **pydantic-settings**
- **httpx** — async-клиенты внешних API
- **APScheduler** — фоновые задачи
- **ReportLab** — PDF
- **python-jose** + **passlib[bcrypt]** — JWT
- **BeautifulSoup4** — парсинг HTML

### Frontend
- **React 18** + **TypeScript 5**
- **Vite 5** (dev-server на порту 3000, прокси `/api → :8000`)
- **React Router v6**
- Без сторонних UI-библиотек: кастомный CSS на CSS-переменных, шрифт Manrope

---

## Структура проекта

```
pao-artur/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI-роутеры
│   │   │   ├── auth.py
│   │   │   ├── schedule.py
│   │   │   ├── career.py
│   │   │   ├── places.py
│   │   │   ├── window.py
│   │   │   ├── portfolio.py
│   │   │   └── deps.py
│   │   ├── core/             # Бизнес-логика
│   │   │   ├── schedule_logic.py
│   │   │   ├── career_logic.py
│   │   │   ├── window_logic.py
│   │   │   ├── pdf.py
│   │   │   └── security.py
│   │   ├── models/           # SQLAlchemy ORM
│   │   │   ├── user.py
│   │   │   ├── lesson.py
│   │   │   ├── event.py
│   │   │   └── building.py
│   │   ├── schemas/          # Pydantic схемы
│   │   ├── services/         # Клиенты внешних API
│   │   │   ├── etu.py
│   │   │   ├── yandex.py
│   │   │   ├── twogis.py
│   │   │   ├── kudago.py
│   │   │   ├── timepad.py
│   │   │   ├── researchinspb.py
│   │   │   ├── spblib.py
│   │   │   ├── wifi_spots.py
│   │   │   ├── petersburg_geo.py
│   │   │   └── notifications.py
│   │   ├── tasks/            # APScheduler
│   │   │   ├── scheduler.py
│   │   │   └── jobs.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
│
└── frontend/
    ├── src/
    │   ├── api/
    │   │   ├── client.ts     # fetch-обёртка с JWT
    │   │   ├── index.ts      # API-методы
    │   │   └── types.ts      # TS-типы ответов
    │   ├── components/
    │   │   ├── Layout.tsx
    │   │   ├── ProtectedRoute.tsx
    │   │   ├── AppIcons.tsx
    │   │   ├── NavIcons.tsx
    │   │   ├── LetiLogo.tsx
    │   │   ├── LetiEmblem.tsx
    │   │   └── Spinner.tsx
    │   ├── pages/
    │   │   ├── LoginPage.tsx
    │   │   ├── RegisterPage.tsx
    │   │   ├── SchedulePage.tsx
    │   │   ├── WindowPage.tsx
    │   │   ├── CareerPage.tsx
    │   │   ├── PlacesPage.tsx
    │   │   └── ProfilePage.tsx
    │   ├── utils/maps.ts
    │   ├── App.tsx
    │   ├── main.tsx
    │   └── index.css
    ├── index.html
    ├── package.json
    ├── tsconfig.json
    └── vite.config.ts
```

---

## Запуск

### Требования
- Python **3.10+**
- Node.js **18+**

### Backend

```bash
cd backend

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt

# Скопируй и при необходимости отредактируй переменные окружения
cp .env.example .env       # Linux/macOS
copy .env.example .env     # Windows

python run.py
```

API: `http://localhost:8000`
Swagger UI: `http://localhost:8000/docs`
Health-check: `http://localhost:8000/health`

При первом запуске создаётся `etu.db` и сидируются 5 корпусов ЛЭТИ.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: `http://localhost:3000`

> Backend должен быть запущен — Vite проксирует `/api` на `http://localhost:8000`.

### Сборка фронтенда

```bash
npm run build      # tsc + vite build → frontend/dist
npm run preview    # просмотр прод-сборки
```

---

## Переменные окружения

`backend/.env` (см. `backend/.env.example`):

| Переменная | По умолчанию | Описание |
|---|---|---|
| `APP_NAME` | `etu-helper` | Название приложения в FastAPI |
| `DATABASE_URL` | `sqlite:///./etu.db` | URL базы (SQLite / Postgres) |
| `ETU_API_BASE` | `https://digital.etu.ru/api` | API расписаний ЛЭТИ |
| `ETU_TRAJECTORIES_API_BASE` | `https://digital.etu.ru/trajectories/api` | API траекторий студента |
| `YANDEX_GEOCODER_API_KEY` | — | Ключ геокодера Яндекс |
| `YANDEX_ROUTER_API_KEY` | — | Ключ роутера Яндекс |
| `YANDEX_GEOCODER_URL` | `geocode-maps.yandex.ru/1.x` | |
| `YANDEX_ROUTER_URL` | `api.routing.yandex.net/v2/route` | |
| `RESEARCHINSPB_API_BASE` | `researchinspb.ru/api/v1/public` | Карьерные мероприятия |
| `KUDAGO_API_BASE` | `kudago.com/public-api/v1.4` | События в СПб |
| `TIMEPAD_API_BASE` | `api.timepad.ru/v1` | События Timepad |
| `TIMEPAD_API_TOKEN` | — | Опциональный токен Timepad |
| `TWOGIS_API_KEY` | `demo` | Ключ 2GIS для поиска мест |
| `JWT_SECRET` | `change-me-please` | Секрет JWT (обязательно сменить в продакшене) |
| `JWT_ALGORITHM` | `HS256` | |
| `JWT_TTL_MINUTES` | `43200` (30 дней) | |
| `LEAVE_HOME_BUFFER_MINUTES` | `10` | Запас времени поверх маршрута |
| `DEADLINE_REMIND_DAYS` | `3,1` | За сколько дней напоминать о дедлайнах |
| `SCHEDULE_REFRESH_INTERVAL_MIN` | `15` | Частота обновления расписаний |

Без ключей Яндекса сервер запустится — маршруты будут считаться приближённо (haversine + средние скорости 5 км/ч пешком, 20 км/ч транспортом). Для общежитий ЛЭТИ есть хардкод-таблица координат, чтобы не упираться в геокодер.

---

## API

Базовый префикс: `/api`. Все защищённые роуты требуют `Authorization: Bearer <jwt>`.

### Auth (`/api/auth`)

| Метод | Путь | Описание |
|---|---|---|
| POST | `/register` | Регистрация (email + пароль, опционально группа) |
| POST | `/login` | Логин (form-data), возвращает JWT |
| GET | `/me` | Текущий профиль |
| PATCH | `/me` | Обновить профиль (адрес, группа, буфер) |
| POST | `/notification-tokens` | Зарегистрировать push-токен устройства |
| GET | `/check-group/{group}` | Проверить существование группы в ETU |

### Schedule (`/api/schedule`)

| Метод | Путь | Описание |
|---|---|---|
| GET | `/today` | Сегодняшний день + баннер выхода |
| GET | `/day?date=YYYY-MM-DD` | Конкретный день |
| GET | `/week?week_start=YYYY-MM-DD` | Неделя (7 дней) |
| GET | `/by-group/{group}` | Расписание любой группы (публично) |
| GET | `/home-route?date=...` | Маршрут от последней пары до дома |
| GET | `/to-uni-route?date=...` | Маршрут от дома до первой пары |
| POST | `/refresh` | Принудительная синхронизация расписания |

### Career (`/api/career`)

| Метод | Путь | Описание |
|---|---|---|
| GET | `/feed` | Лента мероприятий с бейджами и фильтрами |
| GET | `/events/{id}` | Карточка мероприятия |
| POST | `/events/{id}/participation` | Отметить участие (`status`, `role`, `note`) |
| DELETE | `/events/{id}/participation` | Снять отметку |
| POST | `/refresh` | Синхронизация мероприятий |
| POST | `/sync-trajectory` | Подтянуть траекторию студента из ETU |

### Window (`/api/window`)

| Метод | Путь | Описание |
|---|---|---|
| GET | `/list?date=...` | Окна расписания + кандидаты рядом |

### Places (`/api/places`)

| Метод | Путь | Описание |
|---|---|---|
| GET | `/search?q=...&lat=...&lon=...&wifi=true` | Поиск мест через 2GIS |

### Portfolio (`/api/portfolio`)

| Метод | Путь | Описание |
|---|---|---|
| GET | `/pdf` | Скачать PDF портфолио |

Полная документация — Swagger UI на `/docs`.

---

## Фоновые задачи

`backend/app/tasks/scheduler.py` (APScheduler):

| Задача | Расписание | Действие |
|---|---|---|
| `refresh_all_schedules` | каждые `SCHEDULE_REFRESH_INTERVAL_MIN` минут | Обновляет расписания всех групп. Сравнивает по fingerprint и шлёт push «пара отменена» / «аудитория изменена» |
| `push_leave_home_alerts` | каждую минуту | Шлёт «пора выходить» за минуту до расчётного времени |
| `refresh_all_events` | ежедневно в 04:00 | Подтягивает свежие мероприятия из всех источников |
| `remind_deadlines` | ежедневно в 09:30 | Напоминает о дедлайнах за `DEADLINE_REMIND_DAYS` дней |

`backend/app/services/notifications.py` — заглушка push-доставки. Чтобы подключить реальный FCM/APNs, замени `_deliver`.

---

## Внешние интеграции

| Назначение | Сервис | Запасной путь |
|---|---|---|
| Расписание группы | `digital.etu.ru/api/schedule` | — |
| Траектория студента | `digital.etu.ru/trajectories/api` | — |
| Геокодинг адресов | Яндекс Геокодер | Хардкод координат общежитий → `petersburg_geo` (Nominatim) |
| Маршруты | Яндекс Маршрутизатор | Haversine + средние скорости |
| Карьерные события | ResearchInSPB, Timepad | — |
| События / окна | KudaGo | — |
| Места и точки Wi-Fi | 2GIS | `wifi_spots` (открытые данные) |
| Библиотеки СПб | `spblib` | — |
| Push-уведомления | Заглушка → FCM/APNs | `notifications._deliver` |

---

## База данных

SQLite (по умолчанию) → `backend/etu.db`. Переключение на Postgres — через `DATABASE_URL`.

Основные таблицы:

- **`users`** — id, email, hashed_password, full_name, etu_group, speciality, home_address, home_lat, home_lon, leave_buffer_minutes, created_at
- **`lessons`** — etu_lesson_id, etu_group, subject, kind, teacher, starts_at, ends_at, building_code, room, is_cancelled, fingerprint
- **`schedule_snapshots`** — etu_group, raw_hash, created_at
- **`buildings`** — code, name, address, lat, lon (5 корпусов сидируются при старте)
- **`career_events`** — external_id, source, title, description, url, starts_at, ends_at, registration_deadline, is_online, has_prize, location, direction, tags, price, is_it_event
- **`event_participations`** — user_id, event_id, status, role, note, completed_at
- **`notification_tokens`** — user_id, token, platform

---

## Страницы фронтенда

| Маршрут | Защищён | Компонент |
|---|---|---|
| `/login` | нет | `LoginPage` |
| `/register` | нет | `RegisterPage` |
| `/schedule` | да | `SchedulePage` — день/неделя, маршруты, переходы |
| `/window` | да | `WindowPage` — окна и кандидаты |
| `/career` | да | `CareerPage` — лента + табы по статусам |
| `/places` | да | `PlacesPage` — места по геолокации |
| `/profile` | да | `ProfilePage` — профиль и адрес дома |
| `/` | да | редирект на `/schedule` |
| `*` | да | редирект на `/schedule` |

`Layout` рендерит сайдбар на десктопе и нижнюю навигацию + верхнюю шапку на мобильных (`<= 768px`).

JWT-токен хранится в `localStorage` под ключом `etu_token`. На 401 — редирект на `/login`.

---

## Разработка

### Backend
- Точка входа: `backend/run.py` → `uvicorn app.main:app --reload`
- Логи: stdlib `logging` (INFO по умолчанию)
- Хот-релоад работает «из коробки» через uvicorn `--reload`

### Frontend
- Дев-сервер: `npm run dev` (Vite + HMR)
- Прод-сборка: `npm run build`
- TypeScript-проверка автоматически перед билдом

### Тесты
В проекте пока нет тестов. Swagger UI на `/docs` — основной способ ручной проверки API.

### Деплой
- Backend: любой ASGI-хостинг (uvicorn / gunicorn + uvicorn worker)
- Frontend: статика из `frontend/dist` + reverse proxy на backend (`/api → :8000`)
- Не забудь сменить `JWT_SECRET` и реальные ключи Яндекса в проде
