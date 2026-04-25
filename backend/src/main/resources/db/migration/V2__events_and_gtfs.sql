-- ============================================================
-- V2: Мероприятия ЕПНиВШ, участие пользователей, GTFS-транспорт
-- ============================================================

CREATE TABLE events_research (
    id              BIGSERIAL PRIMARY KEY,
    external_id     INTEGER UNIQUE NOT NULL,
    title           TEXT NOT NULL,
    title_eng       TEXT,
    cypher          VARCHAR(100),
    organizer       TEXT,
    event_type      VARCHAR(100),
    format          VARCHAR(50),
    reg_start       TIMESTAMP WITH TIME ZONE,
    reg_end         TIMESTAMP WITH TIME ZONE,
    starts_at       TIMESTAMP WITH TIME ZONE,
    ends_at         TIMESTAMP WITH TIME ZONE,
    lat             DOUBLE PRECISION,
    lon             DOUBLE PRECISION,
    location        TEXT,
    members_statuses JSONB DEFAULT '[]',
    places_number   INTEGER,
    raw             JSONB,
    synced_at       TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_events_starts_at ON events_research(starts_at);
CREATE INDEX idx_events_reg_end ON events_research(reg_end);

CREATE TABLE user_events (
    user_id     BIGINT REFERENCES users(id) ON DELETE CASCADE,
    event_id    BIGINT REFERENCES events_research(id) ON DELETE CASCADE,
    status      VARCHAR(20) NOT NULL,  -- going | attended | skipped
    role        VARCHAR(50),           -- participant | speaker | winner
    comment     TEXT,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (user_id, event_id)
);

-- GTFS транспорт СПб
CREATE TABLE gtfs_stops (
    stop_id     VARCHAR(50) PRIMARY KEY,
    name        TEXT NOT NULL,
    lat         DOUBLE PRECISION,
    lon         DOUBLE PRECISION
);

CREATE TABLE gtfs_routes (
    route_id        VARCHAR(50) PRIMARY KEY,
    short_name      VARCHAR(20),
    long_name       TEXT,
    transport_type  INTEGER  -- 0=трамвай, 3=автобус, 11=троллейбус, 109=метро
);

CREATE TABLE gtfs_trips (
    trip_id     VARCHAR(100) PRIMARY KEY,
    route_id    VARCHAR(50) REFERENCES gtfs_routes(route_id),
    service_id  VARCHAR(50)
);

CREATE TABLE gtfs_stop_times (
    trip_id         VARCHAR(100) REFERENCES gtfs_trips(trip_id),
    stop_id         VARCHAR(50) REFERENCES gtfs_stops(stop_id),
    arrival_time    TIME,
    departure_time  TIME,
    stop_sequence   INTEGER,
    PRIMARY KEY (trip_id, stop_sequence)
);

CREATE TABLE gtfs_calendar (
    service_id  VARCHAR(50) PRIMARY KEY,
    days_mask   INTEGER,  -- бит-маска: пн=1, вт=2, ..., вс=64
    start_date  DATE,
    end_date    DATE
);

CREATE INDEX idx_gtfs_stop_times_stop ON gtfs_stop_times(stop_id);
