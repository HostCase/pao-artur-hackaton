from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.schedule_logic import (
    build_day_schedule,
    build_day_schedule_for_group,
    build_week_schedule,
    refresh_group_schedule,
)
from app.models import User
from app.schemas.schedule import DayScheduleOut, PublicDayScheduleOut, WeekScheduleOut
from app.services.notifications import NotificationService

router = APIRouter(prefix="/api/schedule", tags=["schedule"])


@router.get("/today", response_model=DayScheduleOut)
async def today(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    if not current.etu_group:
        raise HTTPException(status_code=400, detail="etu_group is not set")
    return await build_day_schedule(db, current, date.today())


@router.get("/day", response_model=DayScheduleOut)
async def day(
    target: date = Query(..., alias="date"),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    if not current.etu_group:
        raise HTTPException(status_code=400, detail="etu_group is not set")
    return await build_day_schedule(db, current, target)


@router.get("/week", response_model=WeekScheduleOut)
async def week(
    week_start: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    if not current.etu_group:
        raise HTTPException(status_code=400, detail="etu_group is not set")
    if week_start is None:
        today_ = date.today()
        week_start = today_ - timedelta(days=today_.weekday())
    return await build_week_schedule(db, current, week_start)


@router.get("/by-group", response_model=PublicDayScheduleOut)
async def by_group(
    group: str = Query(..., description="Номер группы ЛЭТИ, например 1234"),
    target: date | None = Query(default=None, alias="date"),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return await build_day_schedule_for_group(db, group, target or date.today())


@router.post("/refresh", status_code=202)
async def refresh(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    if not current.etu_group:
        raise HTTPException(status_code=400, detail="etu_group is not set")
    await refresh_group_schedule(db, current.etu_group, NotificationService())
    return {"status": "ok"}
