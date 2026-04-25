"""
Воркер notify-departure
Каждые 5 минут проверяет подписки и шлёт пуш «выходи»
когда time_now + travel_time >= departure_time.
"""
import os
import httpx
from apscheduler.schedulers.blocking import BlockingScheduler

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8080")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")


def get_users_to_notify() -> list[dict]:
    """Получить список пользователей, которым пора выходить."""
    try:
        with httpx.Client(base_url=BACKEND_URL, timeout=10) as client:
            # TODO: реализовать GET /internal/notify/departure-queue
            # который возвращает [{user_id, telegram_id, leave_at, first_lesson}]
            return []
    except Exception as e:
        print(f"[notify-departure] Ошибка получения очереди: {e}")
        return []


def send_telegram_push(telegram_id: int, text: str):
    if not TELEGRAM_TOKEN:
        return
    try:
        with httpx.Client(timeout=5) as client:
            client.post(
                f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                json={"chat_id": telegram_id, "text": text, "parse_mode": "Markdown"}
            )
    except Exception as e:
        print(f"[notify-departure] Ошибка отправки TG {telegram_id}: {e}")


def check_and_notify():
    users = get_users_to_notify()
    for user in users:
        msg = (
            f"🚌 *Выходи сейчас!*\n"
            f"Первая пара в *{user.get('first_lesson', '?')}*\n"
            f"Выход в {user.get('leave_at', '?')}"
        )
        if user.get("telegram_id"):
            send_telegram_push(user["telegram_id"], msg)
        print(f"[notify-departure] Пуш → {user.get('telegram_id')}")


if __name__ == "__main__":
    scheduler = BlockingScheduler()
    scheduler.add_job(check_and_notify, "interval", minutes=5)
    print("[notify-departure] Запущен. Интервал: 5 мин.")
    scheduler.start()
