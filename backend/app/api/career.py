from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.career_logic import (
    attach_user_state,
    my_events,
    refresh_events,
    relevant_events_for_user,
    upsert_participation,
)
from app.models import CareerEvent, User
from app.schemas.event import CareerFeed, EventOut, ParticipationIn, ParticipationOut
from app.services.kudago import KudaGoClient, RawKudaGoEvent

router = APIRouter(prefix="/api/career", tags=["career"])


@router.get("/feed", response_model=CareerFeed)
async def feed(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
    limit: int = Query(50, ge=1, le=200),
    only_upcoming: bool = Query(True),
    category: Optional[str] = Query(
        default=None,
        description="Категория фильтра: 'it' — только IT-мероприятия",
    ),
    lat: Optional[float] = Query(default=None, description="Широта для гео-фильтра"),
    lon: Optional[float] = Query(default=None, description="Долгота для гео-фильтра"),
    radius_km: Optional[float] = Query(
        default=None, ge=0.1, le=50.0, description="Радиус поиска в км (требует lat и lon)"
    ),
):
    """
    Без lat/lon/radius_km — возвращает мероприятия из базы (весь СПб).
    С lat+lon+radius_km — живой запрос к KudaGo с гео-фильтром по радиусу.
    ?category=it — только IT-мероприятия (Timepad + KudaGo с IT-ключевыми словами).
    """
    if lat is not None and lon is not None and radius_km is not None:
        raw = await KudaGoClient().fetch_events(
            lat=lat, lon=lon, radius_m=int(radius_km * 1000)
        )
        items = [_raw_to_out(r) for r in raw][:limit]
        return CareerFeed(items=items, total=len(items))

    scored = relevant_events_for_user(
        db, current, only_upcoming=only_upcoming, limit=limit, category=category
    )
    if not scored:
        # Lazy bootstrap: если база ещё не синхронизировалась фоновым джобом,
        # пробуем подтянуть события прямо при первом открытии ленты.
        await refresh_events(db)
        scored = relevant_events_for_user(
            db, current, only_upcoming=only_upcoming, limit=limit, category=category
        )
    items = attach_user_state(db, current, [e for e, _ in scored])
    return CareerFeed(items=items, total=len(items))


@router.get("/my", response_model=CareerFeed)
async def my_events_endpoint(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    items = my_events(db, current)
    return CareerFeed(items=items, total=len(items))


@router.post("/refresh", status_code=202)
async def refresh(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    saved = await refresh_events(db)
    return {"status": "ok", "events": saved}


@router.get("/events/{event_id}")
async def event_detail(
    event_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    event = db.get(CareerEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="event not found")
    items = attach_user_state(db, current, [event])
    return items[0]


@router.post("/events/{event_id}/participation", response_model=ParticipationOut)
async def set_participation(
    event_id: int,
    payload: ParticipationIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    event = db.get(CareerEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="event not found")
    part = upsert_participation(
        db, current, event_id, payload.status, payload.role, payload.note
    )
    return part


def _raw_to_out(raw: RawKudaGoEvent) -> EventOut:
    return EventOut(
        id=None,
        external_id=raw.external_id,
        title=raw.title,
        description=raw.description,
        url=raw.url,
        starts_at=raw.starts_at,
        ends_at=raw.ends_at,
        registration_deadline=None,
        is_online=raw.is_online,
        has_prize=False,
        location=raw.location,
        direction=None,
        tags=raw.tags,
        source="kudago",
        deadline_burning=False,
    )
