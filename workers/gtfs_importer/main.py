"""
Воркер gtfs-importer
Раз в сутки скачивает GTFS feed от orgp.spb.ru (~10 МБ),
распаковывает и загружает в таблицы gtfs_*.
"""
import os
import io
import csv
import zipfile
import httpx
import psycopg2
from apscheduler.schedulers.blocking import BlockingScheduler

GTFS_URL = os.getenv("GTFS_FEED_URL",
    "https://transport.orgp.spb.ru/Portal/transport/internalapi/gtfs/feed.zip")
DATABASE_URL = os.getenv("DATABASE_URL",
    "postgresql://studentspb:password@postgres:5432/studentspb")


def download_feed() -> bytes:
    print(f"[gtfs-importer] Скачиваю {GTFS_URL}...")
    with httpx.Client(timeout=120, follow_redirects=True) as client:
        r = client.get(GTFS_URL)
        r.raise_for_status()
    print(f"[gtfs-importer] Скачано {len(r.content) // 1024} КБ")
    return r.content


def import_stops(cursor, zf: zipfile.ZipFile):
    with zf.open("stops.txt") as f:
        reader = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))
        rows = [(r["stop_id"], r["stop_name"], float(r["stop_lat"]), float(r["stop_lon"])) for r in reader]

    cursor.execute("TRUNCATE gtfs_stops CASCADE")
    cursor.executemany(
        "INSERT INTO gtfs_stops(stop_id, name, lat, lon) VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING",
        rows
    )
    print(f"[gtfs-importer] Остановки: {len(rows)}")


def import_routes(cursor, zf: zipfile.ZipFile):
    with zf.open("routes.txt") as f:
        reader = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))
        rows = [(r["route_id"], r.get("route_short_name"), r.get("route_long_name"), int(r.get("route_type", 3))) for r in reader]

    cursor.execute("TRUNCATE gtfs_routes CASCADE")
    cursor.executemany(
        "INSERT INTO gtfs_routes(route_id, short_name, long_name, transport_type) VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING",
        rows
    )
    print(f"[gtfs-importer] Маршруты: {len(rows)}")


def run_import():
    print("[gtfs-importer] Начало импорта...")
    try:
        raw = download_feed()
    except Exception as e:
        print(f"[gtfs-importer] Не удалось скачать: {e}")
        return

    conn = psycopg2.connect(DATABASE_URL)
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            with conn.cursor() as cur:
                import_stops(cur, zf)
                import_routes(cur, zf)
                # TODO: импорт trips, stop_times, calendar (большие файлы — батчами)
                conn.commit()
        print("[gtfs-importer] Импорт завершён.")
    except Exception as e:
        conn.rollback()
        print(f"[gtfs-importer] Ошибка импорта: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    run_import()

    scheduler = BlockingScheduler()
    scheduler.add_job(run_import, "cron", hour=3, minute=0)  # в 03:00 каждую ночь
    print("[gtfs-importer] Запущен. Импорт каждую ночь в 03:00.")
    scheduler.start()
