"""
Воркер notify-departure
Каждые 5 минут спрашивает backend кому пора выходить
и шлёт Telegram-пуш с напоминанием.
"""
import os

import httpx
from apscheduler.schedulers.blocking import BlockingScheduler

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8080")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")


def get_users_to_notify() -> list[dict]:
    """
    GET /internal/notify/departure-queue
    Возвращает [{user_id, telegram_id, leave_at, first_lesson, duration_min}]
    для пользователей, которым пора выходить прямо сейчас.
    """
    try:
        with httpx.Client(base_url=BACKEND_URL, timeout=10) as client:
            r = client.get("/internal/notify/departure-queue")
            r.raise_for_status()
            return r.json()
    except httpx.HTTPStatusError as e:
        print(f"[notify-departure] HTTP {e.response.status_code} от backend")
        return []
    except Exception as e:
        print(f"[notify-departure] Ошибка получения очереди: {e}")
        return []


def send_telegram_push(telegram_id: int, text: str):
    if not TELEGRAM_TOKEN:
        print("[notify-departure] TELEGRAM_BOT_TOKEN не задан — пуш пропущен")
        return
    try:
        with httpx.Client(timeout=5) as client:
            r = client.post(
                f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                json={"chat_id": telegram_id, "text": text, "parse_mode": "Markdown"},
            )
            r.raise_for_status()
    except Exception as e:
        print(f"[notify-departure] Ошибка отправки TG {telegram_id}: {e}")


def check_and_notify():
    users = get_users_to_notify()
    if not users:
        return

    print(f"[notify-departure] Пуши для {len(users)} пользователей")
    for user in users:
        msg = (
            f"🚌 *Выходи сейчас!*\n"
            f"Первая пара в *{user.get('first_lesson', '?')}*\n"
            f"Время в пути: ~{user.get('duration_min', '?')} мин"
        )
        tg_id = user.get("telegram_id")
        if tg_id:
            send_telegram_push(tg_id, msg)
            print(f"[notify-departure] Пуш → {tg_id}")


if __name__ == "__main__":
    check_and_notify()  # первый прогон сразу при старте

    scheduler = BlockingScheduler()
    scheduler.add_job(check_and_notify, "interval", minutes=5)
    print("[notify-departure] Запущен. Интервал: 5 мин.")
    scheduler.start()
