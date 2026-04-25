"""
Воркер epsvsh-sync
Каждые 6 часов тянет все мероприятия ЕПНиВШ для студентов
и отправляет во внутренний эндпоинт backend.
"""
import os
import httpx
from apscheduler.schedulers.blocking import BlockingScheduler
from workers.shared.db import post_internal

EPSVSH_API = os.getenv("EPSVSH_API_BASE", "https://researchinspb.ru/api/v1")
INTERVAL_HOURS = int(os.getenv("EPSVSH_SYNC_INTERVAL_HOURS", "6"))


def fetch_all_events() -> list[dict]:
    """Постранично забираем все мероприятия."""
    events = []
    page = 1

    with httpx.Client(timeout=30) as client:
        while True:
            try:
                r = client.get(
                    f"{EPSVSH_API}/public/event/",
                    params={"membersStatuses": "student", "isPublished": "true", "page": page}
                )
                if r.status_code != 200:
                    break

                data = r.json()
                batch = data.get("results", [])
                events.extend(batch)
                print(f"[epsvsh-sync] Страница {page}: {len(batch)} событий")

                if not data.get("next"):
                    break
                page += 1

            except Exception as e:
                print(f"[epsvsh-sync] Ошибка на странице {page}: {e}")
                break

    return events


def sync():
    print("[epsvsh-sync] Начало синхронизации...")
    events = fetch_all_events()
    print(f"[epsvsh-sync] Всего событий: {len(events)}")

    if events:
        try:
            result = post_internal("/events/upsert", {"events": events})
            print(f"[epsvsh-sync] Результат: {result}")
        except Exception as e:
            print(f"[epsvsh-sync] Ошибка отправки: {e}")

    print("[epsvsh-sync] Готово.")


if __name__ == "__main__":
    sync()

    scheduler = BlockingScheduler()
    scheduler.add_job(sync, "interval", hours=INTERVAL_HOURS)
    print(f"[epsvsh-sync] Запущен. Интервал: {INTERVAL_HOURS} ч.")
    scheduler.start()
