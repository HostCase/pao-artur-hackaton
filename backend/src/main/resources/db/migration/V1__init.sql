-- ============================================================
-- V1: Базовые таблицы — пользователи, структура вуза, расписание
-- ============================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- Пользователи
CREATE TABLE users (
    id              BIGSERIAL PRIMARY KEY,
    telegram_id     BIGINT UNIQUE,
    email           VARCHAR(255) UNIQUE,
    group_number    VARCHAR(20),
    home_address    TEXT,
    home_lat        DOUBLE PRECISION,
    home_lon        DOUBLE PRECISION,
    fcm_token       TEXT,
    notify_departure BOOLEAN DEFAULT true,
    notify_changes   BOOLEAN DEFAULT true,
    departure_buffer_min INT DEFAULT 10,
    onboarded_at    TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Корпуса ЛЭТИ
CREATE TABLE buildings (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    lat     DOUBLE PRECISION,
    lon     DOUBLE PRECISION
);

INSERT INTO buildings (id, name, address, lat, lon) VALUES
    (1, '1 корпус', 'ул. Профессора Попова, 5', 59.97249, 30.31653),
    (3, '3 корпус', 'ул. Профессора Попова, 5', 59.97218, 30.31724),
    (5, '5 корпус', 'ул. Профессора Попова, 5', 59.97200, 30.31780),
    (7, '7 корпус', 'ул. Профессора Попова, 7', 59.97190, 30.31850);

-- Группы
CREATE TABLE groups (
    id          SERIAL PRIMARY KEY,
    number      VARCHAR(20) UNIQUE NOT NULL,
    faculty     VARCHAR(100),
    program_id  INTEGER
);

-- Учебные программы
CREATE TABLE programs (
    id          SERIAL PRIMARY KEY,
    code        VARCHAR(20) NOT NULL,       -- 09.03.04
    name        TEXT NOT NULL,              -- Программная инженерия
    direction   TEXT
);

-- Дисциплины
CREATE TABLE disciplines (
    id              SERIAL PRIMARY KEY,
    program_id      INTEGER REFERENCES programs(id),
    code            VARCHAR(50),
    name            TEXT NOT NULL,
    semester        INTEGER NOT NULL,
    hours_total     INTEGER DEFAULT 0,
    hours_lect      INTEGER DEFAULT 0,
    hours_pract     INTEGER DEFAULT 0,
    hours_self      INTEGER DEFAULT 0,
    control_form    VARCHAR(50),  -- экзамен | зачёт | кр
    is_elective     BOOLEAN DEFAULT false,
    competencies    JSONB DEFAULT '[]'
);

-- Расписание (горячий кеш)
CREATE TABLE lessons (
    id          BIGSERIAL PRIMARY KEY,
    group_id    INTEGER REFERENCES groups(id),
    week_num    INTEGER NOT NULL,
    weekday     INTEGER NOT NULL,  -- 1=пн, 7=вс
    time_start  TIME NOT NULL,
    time_end    TIME NOT NULL,
    subject     TEXT NOT NULL,
    teacher     TEXT,
    room        VARCHAR(20),
    building_id INTEGER REFERENCES buildings(id),
    lesson_type VARCHAR(50),       -- лекция | практика | лаб
    fetched_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (group_id, week_num, weekday, time_start)
);

CREATE INDEX idx_lessons_group_week ON lessons(group_id, week_num, weekday);

-- Wi-Fi точки
CREATE TABLE wifi_spots (
    id          SERIAL PRIMARY KEY,
    address     TEXT,
    lat         DOUBLE PRECISION,
    lon         DOUBLE PRECISION,
    provider    VARCHAR(100),
    imported_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Библиотеки
CREATE TABLE libraries (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    address     TEXT,
    lat         DOUBLE PRECISION,
    lon         DOUBLE PRECISION,
    hours_raw   TEXT,
    hours_parsed JSONB,
    csb_id      VARCHAR(50),
    imported_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
