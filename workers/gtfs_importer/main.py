"""
Воркер gtfs-importer
Раз в сутки скачивает GTFS feed от orgp.spb.ru (~10 МБ),
распаковывает и загружает все таблицы gtfs_* батчами.
"""
import io
import os
import csv
import zipfile

import httpx
import psycopg2
from apscheduler.schedulers.blocking import BlockingScheduler

GTFS_URL = os.getenv(
    "GTFS_FEED_URL",
    "https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/feed.zip",
)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://studentspb:password@postgres:5432/studentspb",
)
BATCH_SIZE = 5_000  # строк за один executemany — баланс между памятью и числом roundtrip'ов


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _csv_rows(zf: zipfile.ZipFile, filename: str):
    with zf.open(filename) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))


def _insert_batched(cursor, sql: str, rows: list):
    for i in range(0, len(rows), BATCH_SIZE):
        cursor.executemany(sql, rows[i : i + BATCH_SIZE])


def _insert_streaming(cursor, sql: str, gen):
    """Вставка потоком — не грузит весь файл в память (для stop_times)."""
    batch: list = []
    total = 0
    for row in gen:
        batch.append(row)
        if len(batch) >= BATCH_SIZE:
            cursor.executemany(sql, batch)
            total += len(batch)
            batch = []
    if batch:
        cursor.executemany(sql, batch)
        total += len(batch)
    return total


# ─── Импорт таблиц ───────────────────────────────────────────────────────────

def import_stops(cursor, zf: zipfile.ZipFile):
    rows = [
        (r["stop_id"], r["stop_name"], float(r["stop_lon"]), float(r["stop_lat"]))
        for r in _csv_rows(zf, "stops.txt")
    ]
    cursor.execute("TRUNCATE gtfs_stops CASCADE")
    # coords — PostGIS POINT(lon lat), SRID 4326
    _insert_batched(
        cursor,
        "INSERT INTO gtfs_stops(stop_id, name, coords) "
        "VALUES(%s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) ON CONFLICT DO NOTHING",
        rows,
    )
    print(f"[gtfs-importer] Остановки: {len(rows)}")


def import_routes(cursor, zf: zipfile.ZipFile):
    rows = [
        (
            r["route_id"],
            r.get("route_short_name", ""),
            r.get("route_long_name", ""),
            int(r.get("route_type", 3)),
        )
        for r in _csv_rows(zf, "routes.txt")
    ]
    cursor.execute("TRUNCATE gtfs_routes CASCADE")
    _insert_batched(
        cursor,
        "INSERT INTO gtfs_routes(route_id, short_name, long_name, transport_type) "
        "VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING",
        rows,
    )
    print(f"[gtfs-importer] Маршруты: {len(rows)}")


def import_trips(cursor, zf: zipfile.ZipFile):
    rows = [
        (r["trip_id"], r["route_id"], r["service_id"])
        for r in _csv_rows(zf, "trips.txt")
    ]
    cursor.execute("TRUNCATE gtfs_trips CASCADE")
    _insert_batched(
        cursor,
        "INSERT INTO gtfs_trips(trip_id, route_id, service_id) "
        "VALUES(%s,%s,%s) ON CONFLICT DO NOTHING",
        rows,
    )
    print(f"[gtfs-importer] Рейсы: {len(rows)}")


def import_stop_times(cursor, zf: zipfile.ZipFile):
    """stop_times.txt — самый большой файл (миллионы строк), читаем потоком."""
    cursor.execute("TRUNCATE gtfs_stop_times")

    def _gen():
        for r in _csv_rows(zf, "stop_times.txt"):
            yield (
                r["trip_id"],
                r["stop_id"],
                r["arrival_time"],
                r["departure_time"],
                int(r["stop_sequence"]),
            )

    total = _insert_streaming(
        cursor,
        "INSERT INTO gtfs_stop_times(trip_id, stop_id, arrival_time, departure_time, stop_sequence) "
        "VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
        _gen(),
    )
    print(f"[gtfs-importer] Время по остановкам: {total}")


def import_calendar(cursor, zf: zipfile.ZipFile):
    """
    Конвертируем семь булевых полей (mon–sun) в битовую маску:
    бит 0 = понедельник, бит 6 = воскресенье.
    """
    _day_fields = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    rows = []
    for r in _csv_rows(zf, "calendar.txt"):
        mask = sum(int(r.get(d, 0)) << i for i, d in enumerate(_day_fields))
        rows.append((r["service_id"], mask, r["start_date"], r["end_date"]))

    cursor.execute("TRUNCATE gtfs_calendar")
    _insert_batched(
        cursor,
        "INSERT INTO gtfs_calendar(service_id, days_mask, start_date, end_date) "
        "VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING",
        rows,
    )
    print(f"[gtfs-importer] Сервисные календари: {len(rows)}")


# ─── Точка входа ─────────────────────────────────────────────────────────────

def download_feed() -> bytes:
    print(f"[gtfs-importer] Скачиваю {GTFS_URL}...")
    with httpx.Client(timeout=120, follow_redirects=True) as client:
        r = client.get(GTFS_URL)
        r.raise_for_status()
    print(f"[gtfs-importer] Скачано {len(r.content) // 1024} КБ")
    return r.content


def run_import():
    print("[gtfs-importer] Начало импорта...")
    try:
        raw = download_feed()
    except Exception as e:
        print(f"[gtfs-importer] Не удалось скачать feed: {e}")
        return

    conn = psycopg2.connect(DATABASE_URL)
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            available = set(zf.namelist())
            with conn.cursor() as cur:
                import_stops(cur, zf)
                import_routes(cur, zf)
                if "trips.txt" in available:
                    import_trips(cur, zf)
                if "stop_times.txt" in available:
                    import_stop_times(cur, zf)
                if "calendar.txt" in available:
                    import_calendar(cur, zf)
            conn.commit()
        print("[gtfs-importer] Импорт завершён.")
    except Exception as e:
        conn.rollback()
        print(f"[gtfs-importer] Ошибка импорта: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    run_import()  # первый прогон сразу при старте

    scheduler = BlockingScheduler()
    scheduler.add_job(run_import, "cron", hour=3, minute=0)
    print("[gtfs-importer] Запущен. Импорт каждую ночь в 03:00.")
    scheduler.start()
