from __future__ import annotations

import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.config import get_settings
from app.tasks.jobs import (
    push_leave_home_alerts,
    refresh_all_events,
    refresh_all_schedules,
    remind_deadlines,
)

logger = logging.getLogger(__name__)
settings = get_settings()


def build_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="Europe/Moscow")

    scheduler.add_job(
        refresh_all_schedules,
        IntervalTrigger(minutes=settings.schedule_refresh_interval_min),
        id="schedule_refresh",
        replace_existing=True,
    )

    scheduler.add_job(
        push_leave_home_alerts,
        IntervalTrigger(minutes=1),
        id="leave_home_alerts",
        replace_existing=True,
    )

    scheduler.add_job(
        refresh_all_events,
        CronTrigger(hour=4, minute=0),
        id="career_refresh",
        replace_existing=True,
    )

    scheduler.add_job(
        remind_deadlines,
        CronTrigger(hour=9, minute=30),
        id="career_deadlines",
        replace_existing=True,
    )

    return scheduler
