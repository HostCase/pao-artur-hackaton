from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta

from sqlalchemy import select

from app.config import get_settings
from app.core.career_logic import refresh_events, remind_about_deadlines
from app.core.schedule_logic import build_day_schedule, refresh_group_schedule
from app.database import SessionLocal
from app.models import User
from app.services.notifications import NotificationService, PushPayload
from app.services.yandex import YandexClient

logger = logging.getLogger(__name__)
settings = get_settings()


def refresh_all_schedules() -> None:
    asyncio.run(_refresh_all_schedules())


async def _refresh_all_schedules() -> None:
    notifier = NotificationService()
    db = SessionLocal()
    try:
        groups = {
            g for (g,) in db.execute(select(User.etu_group).where(User.etu_group.isnot(None)))
        }
        for group in groups:
            try:
                await refresh_group_schedule(db, group, notifier)
            except Exception:
                logger.exception("refresh_group_schedule failed for %s", group)
    finally:
        db.close()


def refresh_all_events() -> None:
    db = SessionLocal()
    try:
        try:
            asyncio.run(refresh_events(db))
        except Exception:
            logger.exception("refresh_events failed")
    finally:
        db.close()


def remind_deadlines() -> None:
    db = SessionLocal()
    try:
        try:
            remind_about_deadlines(db, NotificationService())
        except Exception:
            logger.exception("remind_about_deadlines failed")
    finally:
        db.close()


def push_leave_home_alerts() -> None:
    asyncio.run(_push_leave_home_alerts())


async def _push_leave_home_alerts() -> None:
    notifier = NotificationService()
    yandex = YandexClient()
    db = SessionLocal()
    try:
        users = db.scalars(select(User).where(User.etu_group.isnot(None))).all()
        now = datetime.now()
        window = timedelta(minutes=2)
        for user in users:
            if not user.notification_tokens:
                continue
            day_plan = await build_day_schedule(db, user, date.today(), yandex)
            banner = day_plan.banner
            if not banner or not banner.leave_at:
                continue
            if abs((banner.leave_at - now).total_seconds()) > window.total_seconds():
                continue
            tokens = [t.token for t in user.notification_tokens]
            notifier.send_to_tokens(
                tokens,
                PushPayload(
                    title="Пора выходить",
                    body=banner.text,
                    data={"type": "leave_home"},
                ),
            )
    finally:
        db.close()
