"""
Воркер schedule-sync
Каждые 15 минут тянет расписание всех активных групп из API ЛЭТИ
и отправляет во внутренний эндпоинт backend.
При изменении данных публикует событие в Redis pub/sub → backend рассылает пуши.
"""
import os
import json
import hashlib
from datetime import date

import httpx
import redis
from apscheduler.schedulers.blocking import BlockingScheduler

from workers.shared.db import post_internal

ETU_API = os.getenv("ETU_API_BASE", "https://digital.etu.ru/api")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
INTERVAL_MINUTES = int(os.getenv("SCHEDULE_SYNC_INTERVAL", "15"))
ACTIVE_GROUPS = os.getenv("ACTIVE_GROUPS", "0304,0305,0306").split(",")

_redis = redis.from_url(REDIS_URL, decode_responses=True)


def get_current_week() -> int:
    """Номер учебной недели считается от 1 сентября текущего учебного года."""
    today = date.today()
    # Учебный год начинается в сентябре; до сентября — прошлый год
    year = today.year if today.month >= 9 else today.year - 1
    semester_start = date(year, 9, 1)
    return max(1, (today - semester_start).days // 7 + 1)


def fetch_week_schedule(group_id: str, week_num: int) -> dict | None:
    try:
        with httpx.Client(timeout=10) as client:
            r = client.get(f"{ETU_API}/schedule/groups/{group_id}/week/{week_num}")
            if r.status_code == 200:
                return r.json()
            print(f"[schedule-sync] Группа {group_id}: статус {r.status_code}")
    except Exception as e:
        print(f"[schedule-sync] Ошибка для группы {group_id}: {e}")
    return None


def _lessons_hash(lessons: list) -> str:
    serialized = json.dumps(lessons, sort_keys=True, ensure_ascii=False)
    return hashlib.md5(serialized.encode()).hexdigest()


def sync():
    print(f"[schedule-sync] Синхронизация {len(ACTIVE_GROUPS)} групп...")
    week = get_current_week()

    for group in ACTIVE_GROUPS:
        data = fetch_week_schedule(group, week)
        if not data:
            continue

        lessons = data.get("lessons", [])
        new_hash = _lessons_hash(lessons)
        cache_key = f"schedule_hash:{group}:w{week}"
        old_hash = _redis.get(cache_key)

        try:
            post_internal("/schedule/upsert", {
                "groupNumber": group,
                "weekNum": week,
                "lessons": lessons,
            })
        except Exception as e:
            print(f"[schedule-sync] Не удалось отправить данные для {group}: {e}")
            continue

        if old_hash and old_hash != new_hash:
            _redis.publish("schedule:changes", json.dumps({
                "group": group,
                "week": week,
                "hash_old": old_hash,
                "hash_new": new_hash,
            }))
            print(f"[schedule-sync] Изменение расписания группы {group} — событие опубликовано")

        # Хэш храним 3 часа — перекрывает несколько циклов синхронизации
        _redis.setex(cache_key, 3 * 3600, new_hash)
        print(f"[schedule-sync] Группа {group}: ok (неделя {week})")

    print("[schedule-sync] Готово.")


if __name__ == "__main__":
    sync()  # первый прогон сразу при старте

    scheduler = BlockingScheduler()
    scheduler.add_job(sync, "interval", minutes=INTERVAL_MINUTES)
    print(f"[schedule-sync] Запущен. Интервал: {INTERVAL_MINUTES} мин.")
    scheduler.start()
