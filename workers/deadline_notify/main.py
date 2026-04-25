"""
Воркер deadline-notify
Раз в день в 10:00 ищет мероприятия с дедлайном регистрации
через 1 или 3 дня и шлёт пуш подписанным пользователям.
"""
import os
import httpx
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import date, timedelta

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8080")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
NOTIFY_DAYS = [1, 3]


def get_expiring_events(days_left: int) -> list[dict]:
    target_date = date.today() + timedelta(days=days_left)
    try:
        with httpx.Client(base_url=BACKEND_URL, timeout=10) as client:
            # TODO: реализовать GET /internal/events/expiring?date=YYYY-MM-DD
            return []
    except Exception as e:
        print(f"[deadline-notify] Ошибка: {e}")
        return []


def send_telegram(telegram_id: int, text: str):
    if not TELEGRAM_TOKEN:
        return
    try:
        httpx.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            json={"chat_id": telegram_id, "text": text, "parse_mode": "Markdown"}
        )
    except Exception as e:
        print(f"[deadline-notify] TG ошибка: {e}")


def run():
    print("[deadline-notify] Проверка дедлайнов...")
    for days in NOTIFY_DAYS:
        events = get_expiring_events(days)
        for event in events:
            for user in event.get("subscribed_users", []):
                msg = (
                    f"⏰ *Осталось {days} {'день' if days == 1 else 'дня'}!*\n"
                    f"Регистрация на *{event['title']}*\n"
                    f"Организатор: {event.get('organizer', '?')}\n"
                    f"Дедлайн: {event.get('reg_end', '?')}"
                )
                send_telegram(user["telegram_id"], msg)
    print("[deadline-notify] Готово.")


if __name__ == "__main__":
    run()

    scheduler = BlockingScheduler()
    scheduler.add_job(run, "cron", hour=10, minute=0)
    print("[deadline-notify] Запущен. Каждый день в 10:00.")
    scheduler.start()
