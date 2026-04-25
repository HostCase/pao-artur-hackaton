"""
Воркер schedule-sync
Каждые 15 минут тянет расписание всех активных групп из API ЛЭТИ
и отправляет во внутренний эндпоинт backend.
"""
import os
import time
import httpx
from apscheduler.schedulers.blocking import BlockingScheduler
from workers.shared.db import post_internal

ETU_API = os.getenv("ETU_API_BASE", "https://digital.etu.ru/api")
INTERVAL_MINUTES = int(os.getenv("SCHEDULE_SYNC_INTERVAL", "15"))

# Список активных групп (в проде берётся из БД)
ACTIVE_GROUPS = os.getenv("ACTIVE_GROUPS", "0304,0305,0306").split(",")


def fetch_week_schedule(group_id: str, week_num: int) -> dict | None:
    try:
        with httpx.Client(timeout=10) as client:
            r = client.get(f"{ETU_API}/schedule/groups/{group_id}/week/{week_num}")
            if r.status_code == 200:
                return r.json()
    except Exception as e:
        print(f"[schedule-sync] Ошибка для группы {group_id}: {e}")
    return None


def get_current_week() -> int:
    """Определить текущий номер учебной недели (упрощённо)."""
    from datetime import date
    delta = date.today() - date(2025, 9, 1)
    return max(1, delta.days // 7 + 1)


def sync():
    print(f"[schedule-sync] Синхронизация {len(ACTIVE_GROUPS)} групп...")
    week = get_current_week()

    for group in ACTIVE_GROUPS:
        data = fetch_week_schedule(group, week)
        if data:
            try:
                result = post_internal("/schedule/upsert", {
                    "groupNumber": group,
                    "weekNum": week,
                    "lessons": data.get("lessons", [])
                })
                print(f"[schedule-sync] Группа {group}: {result}")
            except Exception as e:
                print(f"[schedule-sync] Не удалось отправить для {group}: {e}")

    print("[schedule-sync] Готово.")


if __name__ == "__main__":
    sync()  # первый прогон сразу при запуске

    scheduler = BlockingScheduler()
    scheduler.add_job(sync, "interval", minutes=INTERVAL_MINUTES)
    print(f"[schedule-sync] Запущен. Интервал: {INTERVAL_MINUTES} мин.")
    scheduler.start()
