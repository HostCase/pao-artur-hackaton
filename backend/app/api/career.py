from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.career_logic import (
    attach_user_state,
    refresh_events,
    relevant_events_for_user,
    upsert_participation,
)
from app.models import CareerEvent, User
from app.schemas.event import CareerFeed, ParticipationIn, ParticipationOut

router = APIRouter(prefix="/api/career", tags=["career"])


@router.get("/feed", response_model=CareerFeed)
async def feed(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
    limit: int = Query(50, ge=1, le=200),
    only_upcoming: bool = Query(True),
):
    scored = relevant_events_for_user(db, current, only_upcoming=only_upcoming, limit=limit)
    if not scored:
        # Lazy bootstrap: если база ещё не синхронизировалась фоновым джобом,
        # пробуем подтянуть события прямо при первом открытии ленты.
        await refresh_events(db)
        scored = relevant_events_for_user(db, current, only_upcoming=only_upcoming, limit=limit)
    items = attach_user_state(db, current, [e for e, _ in scored])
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
