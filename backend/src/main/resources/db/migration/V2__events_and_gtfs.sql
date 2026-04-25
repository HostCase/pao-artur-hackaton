-- ============================================================
-- V2: Мероприятия ЕПНиВШ и GTFS-транспорт
-- ============================================================

-- Мероприятия ЕПНиВШ
CREATE TABLE events_research (
    id                  BIGSERIAL PRIMARY KEY,
    external_id         INTEGER UNIQUE NOT NULL,
    title               TEXT NOT NULL,
    title_eng           TEXT,
    cypher              TEXT,
    organizer           TEXT,
    event_type          VARCHAR(100),
    format              VARCHAR(50),   -- offline | online | mixed
    reg_start           TIMESTAMP WITH TIME ZONE,
    reg_end             TIMESTAMP WITH TIME ZONE,
    starts_at           TIMESTAMP WITH TIME ZONE,
    ends_at             TIMESTAMP WITH TIME ZONE,
    lat                 DOUBLE PRECISION,
    lon                 DOUBLE PRECISION,
    location            TEXT,
    members_statuses    JSONB DEFAULT '[]',
    places_number       INTEGER,
    is_published        BOOLEAN DEFAULT true,
    raw                 JSONB,
    synced_at           TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_events_reg_end ON events_research(reg_end);
CREATE INDEX idx_events_starts ON events_research(starts_at);

-- Участие пользователей в мероприятиях
CREATE TABLE user_events (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT REFERENCES users(id) ON DELETE CASCADE,
    event_id    BIGINT REFERENCES events_research(id) ON DELETE CASCADE,
    status      VARCHAR(50) NOT NULL,  -- going | attended | skipped
    role        VARCHAR(50),           -- participant | speaker | winner
    comment     TEXT,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (user_id, event_id)
);

-- GTFS: остановки
CREATE TABLE gtfs_stops (
    stop_id     VARCHAR(50) PRIMARY KEY,
    name        TEXT NOT NULL,
    lat         DOUBLE PRECISION NOT NULL,
    lon         DOUBLE PRECISION NOT NULL
);

CREATE INDEX idx_gtfs_stops_geo ON gtfs_stops USING GIST (
    ST_SetSRID(ST_MakePoint(lon, lat), 4326)
);

-- GTFS: маршруты
CREATE TABLE gtfs_routes (
    route_id        VARCHAR(50) PRIMARY KEY,
    short_name      VARCHAR(50),
    long_name       TEXT,
    transport_type  INTEGER  -- 0=трамвай, 1=метро, 2=жд, 3=автобус, 11=троллейбус
);

-- GTFS: рейсы
CREATE TABLE gtfs_trips (
    trip_id     VARCHAR(100) PRIMARY KEY,
    route_id    VARCHAR(50) REFERENCES gtfs_routes(route_id),
    service_id  VARCHAR(50)
);

CREATE INDEX idx_gtfs_trips_route ON gtfs_trips(route_id);

-- GTFS: время остановок
CREATE TABLE gtfs_stop_times (
    trip_id         VARCHAR(100) REFERENCES gtfs_trips(trip_id),
    stop_id         VARCHAR(50) REFERENCES gtfs_stops(stop_id),
    arrival_time    VARCHAR(8),   -- HH:MM:SS (может быть > 24:00)
    departure_time  VARCHAR(8),
    stop_sequence   INTEGER,
    PRIMARY KEY (trip_id, stop_sequence)
);

CREATE INDEX idx_gtfs_stop_times_stop ON gtfs_stop_times(stop_id);
CREATE INDEX idx_gtfs_stop_times_trip ON gtfs_stop_times(trip_id);

-- GTFS: календарь
CREATE TABLE gtfs_calendar (
    service_id  VARCHAR(50) PRIMARY KEY,
    monday      BOOLEAN DEFAULT false,
    tuesday     BOOLEAN DEFAULT false,
    wednesday   BOOLEAN DEFAULT false,
    thursday    BOOLEAN DEFAULT false,
    friday      BOOLEAN DEFAULT false,
    saturday    BOOLEAN DEFAULT false,
    sunday      BOOLEAN DEFAULT false,
    start_date  DATE,
    end_date    DATE
);
