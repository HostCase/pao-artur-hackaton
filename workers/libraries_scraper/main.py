"""
Воркер libraries-scraper (P2 — низкий приоритет)
Раз в неделю парсит spblib.ru и обновляет часы работы библиотек.
⚠️ Нестабильный источник — падает мягко, не блокирует остальные воркеры.
"""
import os
import re
import httpx
import psycopg2
from bs4 import BeautifulSoup
from apscheduler.schedulers.blocking import BlockingScheduler

SPBLIB_BASE = "https://spblib.ru"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://studentspb:password@postgres:5432/studentspb")


# Паттерны для парсинга часов работы из свободного текста
HOURS_PATTERNS = [
    # "Пн-Пт 10:00-20:00"
    r'([А-Яа-я]{2})-([А-Яа-я]{2})\s+(\d{1,2}:\d{2})-(\d{1,2}:\d{2})',
    # "Пн, Вт 10:00–20:00"
    r'([А-Яа-я]{2}(?:,\s*[А-Яа-я]{2})*)\s+(\d{1,2}:\d{2})[–-](\d{1,2}:\d{2})',
]


def parse_hours(raw: str) -> dict:
    """
    Пытается разобрать строку вида 'Пн-Пт 10:00-20:00, Сб 11:00-18:00, Вс выходной'.
    Возвращает словарь или пустой dict если не распознано.
    """
    result = {}
    if not raw:
        return result

    try:
        for pattern in HOURS_PATTERNS:
            matches = re.findall(pattern, raw)
            for match in matches:
                result[str(match)] = True  # упрощённо
    except Exception:
        pass  # всегда падаем мягко

    return result


def scrape_library_page(library_id: str) -> dict | None:
    """Скрапим страницу одной библиотеки."""
    url = f"{SPBLIB_BASE}/libraries/-/library/sigla/{library_id}"
    try:
        with httpx.Client(timeout=10, follow_redirects=True) as client:
            r = client.get(url)
            if r.status_code != 200:
                return None

        soup = BeautifulSoup(r.text, "html.parser")

        # TODO: найти актуальные CSS-селекторы на spblib.ru
        # Пример (нужно проверить в браузере):
        hours_el = soup.select_one(".library-hours, .work-time, [class*='hours']")
        hours_raw = hours_el.get_text(strip=True) if hours_el else ""

        return {
            "hours_raw": hours_raw,
            "hours_parsed": parse_hours(hours_raw)
        }
    except Exception as e:
        print(f"[libraries-scraper] Ошибка для {library_id}: {e}")
        return None


def run():
    print("[libraries-scraper] Начало скрапинга библиотек...")
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, csb_id FROM libraries WHERE csb_id IS NOT NULL LIMIT 200")
            libraries = cur.fetchall()

        updated = 0
        for lib_id, csb_id in libraries:
            info = scrape_library_page(csb_id)
            if info and info["hours_raw"]:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE libraries SET hours_raw=%s, hours_parsed=%s WHERE id=%s",
                        (info["hours_raw"], str(info["hours_parsed"]), lib_id)
                    )
                updated += 1

        conn.commit()
        print(f"[libraries-scraper] Обновлено: {updated}/{len(libraries)}")
    except Exception as e:
        conn.rollback()
        print(f"[libraries-scraper] Ошибка: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    run()

    scheduler = BlockingScheduler()
    scheduler.add_job(run, "cron", day_of_week="mon", hour=4, minute=0)
    print("[libraries-scraper] Запущен. Каждый понедельник в 04:00.")
    scheduler.start()
