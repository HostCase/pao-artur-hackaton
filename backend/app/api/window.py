from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.window_logic import (
    ScheduleWindow,
    WindowCandidate,
    detect_windows,
    enrich_windows,
)
from app.models import Building, User
from app.schemas.window import (
    BuildingRefOut,
    CoordsOut,
    ScheduleWindowOut,
    WindowCandidateOut,
    WindowResponseOut,
)

router = APIRouter(prefix="/api/v1/window", tags=["window"])


@router.get("/today", response_model=WindowResponseOut)
async def window_today(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """Возвращает все окна >2 ч в расписании сегодня с кандидатами куда сходить."""
    if not current.etu_group:
        raise HTTPException(status_code=400, detail="etu_group is not set")

    windows = await detect_windows(db, current, date.today())
    windows = await enrich_windows(windows)

    return WindowResponseOut(windows=[_to_out(w) for w in windows])


@router.get("/day", response_model=WindowResponseOut)
async def window_day(
    target: date = Query(..., alias="date"),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """Возвращает окна для произвольного дня."""
    if not current.etu_group:
        raise HTTPException(status_code=400, detail="etu_group is not set")

    windows = await detect_windows(db, current, target)
    windows = await enrich_windows(windows)

    return WindowResponseOut(windows=[_to_out(w) for w in windows])


# ---------------------------------------------------------------------------
# Serialisers
# ---------------------------------------------------------------------------

def _to_out(w: ScheduleWindow) -> ScheduleWindowOut:
    return ScheduleWindowOut(
        starts_at=w.starts_at,
        ends_at=w.ends_at,
        duration_min=w.duration_min,
        from_building=_building_out(w.from_building),
        to_building=_building_out(w.to_building),
        candidates=[_candidate_out(c) for c in w.candidates],
    )


def _building_out(b: Optional[Building]) -> Optional[BuildingRefOut]:
    if not b:
        return None
    return BuildingRefOut(id=b.id, name=b.name, coords=CoordsOut(lat=b.lat, lon=b.lon))


def _candidate_out(c: WindowCandidate) -> WindowCandidateOut:
    return WindowCandidateOut(
        type=c.type,
        id=c.id,
        title=c.title,
        address=c.address,
        coords=CoordsOut(lat=c.lat, lon=c.lon),
        travel_min_to=c.travel_min_to,
        travel_min_back=c.travel_min_back,
        useful_min=c.useful_min,
        open_until=c.open_until,
        starts_at=c.starts_at,
    )
