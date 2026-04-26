from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config import get_settings

from app.models import CareerEvent, EventParticipation, User
from app.schemas.event import EventOut, _detect_it
from app.services.etu import ETUClient
from app.services.kudago import KudaGoClient, RawKudaGoEvent
from app.services.notifications import NotificationService, PushPayload
from app.services.researchinspb import RawCareerEvent, ResearchInSpbClient
from app.services.timepad import RawTimepadEvent, TimepadClient

logger = logging.getLogger(__name__)
settings = get_settings()


async def refresh_events(db: Session) -> int:
    existing = {e.external_id: e for e in db.scalars(select(CareerEvent)).all()}
    saved = 0

                                       
    try:
        research_events = await ResearchInSpbClient().fetch_events()
        logger.info("researchinspb: получено %d событий", len(research_events))
        for raw in research_events:
            if not raw.external_id:
                continue
            target = existing.get(raw.external_id)
            if target is None:
                target = CareerEvent(external_id=raw.external_id)
                db.add(target)
                existing[raw.external_id] = target
            _apply_research_raw(target, raw)
            saved += 1
    except Exception:
        logger.exception("researchinspb: ошибка при синхронизации")

                                
    try:
        kudago_events = await KudaGoClient().fetch_events()
        logger.info("kudago: получено %d событий", len(kudago_events))
        for raw in kudago_events:
            if not raw.external_id:
                continue
            target = existing.get(raw.external_id)
            if target is None:
                target = CareerEvent(external_id=raw.external_id)
                db.add(target)
                existing[raw.external_id] = target
            _apply_kudago_raw(target, raw)
            saved += 1
    except Exception:
        logger.exception("kudago: ошибка при синхронизации")

                                 
    try:
        timepad_events = await TimepadClient().fetch_events()
        logger.info("timepad: получено %d событий", len(timepad_events))
        for raw in timepad_events:
            if not raw.external_id:
                continue
            target = existing.get(raw.external_id)
            if target is None:
                target = CareerEvent(external_id=raw.external_id)
                db.add(target)
                existing[raw.external_id] = target
            _apply_timepad_raw(target, raw)
            saved += 1
    except Exception:
        logger.exception("timepad: ошибка при синхронизации")

    try:
        db.commit()
        logger.info("refresh_events: сохранено/обновлено %d событий", saved)
    except Exception:
        logger.exception("refresh_events: db.commit() упал")
        db.rollback()
        raise

    return saved


def _apply_research_raw(model: CareerEvent, raw: RawCareerEvent) -> None:
    model.source = "researchinspb"
    model.title = raw.title
    model.description = raw.description
    model.url = raw.url
    model.starts_at = raw.starts_at
    model.ends_at = raw.ends_at
    model.registration_deadline = raw.registration_deadline
    model.is_online = raw.is_online
    model.has_prize = raw.has_prize
    model.location = raw.location
    model.direction = raw.direction
    model.tags = raw.tags
    try:
        model.raw_payload = json.dumps(raw.raw, ensure_ascii=False)[:8000]
    except Exception:
        model.raw_payload = None


def _apply_timepad_raw(model: CareerEvent, raw: RawTimepadEvent) -> None:
    model.source = "timepad"
    model.title = raw.title
    model.description = raw.description
    model.url = raw.url
    model.starts_at = raw.starts_at
    model.ends_at = raw.ends_at
    model.registration_deadline = raw.registration_deadline
    model.is_online = raw.is_online
    model.has_prize = False
    model.location = raw.location
    model.direction = "it"
    model.tags = raw.tags
    model.price = raw.price
    try:
        model.raw_payload = json.dumps(raw.raw, ensure_ascii=False)[:8000]
    except Exception:
        model.raw_payload = None


def _apply_kudago_raw(model: CareerEvent, raw: RawKudaGoEvent) -> None:
    model.source = "kudago"
    model.title = raw.title
    model.description = raw.description
    model.url = raw.url
    model.starts_at = raw.starts_at
    model.ends_at = raw.ends_at
    model.registration_deadline = None
    model.is_online = raw.is_online
    model.has_prize = False
    model.location = raw.location
    model.direction = None
    model.tags = raw.tags
    try:
        model.raw_payload = json.dumps(raw.raw, ensure_ascii=False)[:8000]
    except Exception:
        model.raw_payload = None


async def sync_user_trajectory(db: Session, user: User) -> None:
    if not user.etu_student_id:
        return
    client = ETUClient()
    trajectory = await client.fetch_trajectory(user.etu_student_id)
    if not trajectory:
        return
    user.speciality = trajectory.speciality
    user.disciplines = ",".join(trajectory.disciplines)[:2048]
    db.commit()


_IT_SQL_KEYWORDS = [
    "it", "ai", "python", "java", "хакатон", "hackathon",
    "программир", "разработ", "технолог", "цифров", "data",
    "devops", "backend", "frontend", "mobile", "нейросет",
]


def relevant_events_for_user(
    db: Session,
    user: User,
    only_upcoming: bool = True,
    limit: int = 100,
    category: Optional[str] = None,
) -> List[Tuple[CareerEvent, float]]:
    stmt = select(CareerEvent)
    if only_upcoming:
        cutoff = datetime.now()
        stmt = stmt.where(
            (CareerEvent.starts_at == None) | (CareerEvent.starts_at >= cutoff)              
        )
    if category == "it":
        it_conditions = [CareerEvent.source == "timepad", CareerEvent.direction == "it"]
        for kw in _IT_SQL_KEYWORDS:
            it_conditions.append(CareerEvent.title.ilike(f"%{kw}%"))
            it_conditions.append(CareerEvent.tags.ilike(f"%{kw}%"))
        stmt = stmt.where(or_(*it_conditions))
    candidates = db.scalars(stmt).all()

    user_keywords = _user_keywords(user)
    scored: List[Tuple[CareerEvent, float]] = []
    for ev in candidates:
        score = _score_event(ev, user_keywords)
        scored.append((ev, score))
    scored.sort(key=lambda x: (-x[1], x[0].registration_deadline or x[0].starts_at or datetime.max))
    return scored[:limit]


def _user_keywords(user: User) -> List[str]:
    parts: List[str] = []
    if user.speciality:
        parts.append(user.speciality)
    if user.disciplines:
        parts.extend(d.strip() for d in user.disciplines.split(",") if d.strip())
    return [p.lower() for p in parts]


def _score_event(ev: CareerEvent, keywords: List[str]) -> float:
    if not keywords:
        return 1.0
    haystack = " ".join(
        filter(None, [ev.title, ev.description or "", ev.direction or "", ev.tags or ""])
    ).lower()
    score = 0.0
    for kw in keywords:
        if kw and kw in haystack:
            score += 1.0
    if ev.registration_deadline:
        days_left = (ev.registration_deadline - datetime.now()).days
        if 0 <= days_left <= 7:
            score += 0.5
    if ev.has_prize:
        score += 0.2
    return score


def attach_user_state(
    db: Session, user: User, events: List[CareerEvent]
) -> List[EventOut]:
    if not events:
        return []
    parts = {
        p.event_id: p
        for p in db.scalars(
            select(EventParticipation).where(EventParticipation.user_id == user.id)
        ).all()
    }
    now = datetime.now()
    out: List[EventOut] = []
    for ev in events:
        burning = bool(
            ev.registration_deadline
            and timedelta(0) <= ev.registration_deadline - now <= timedelta(days=3)
        )
        part = parts.get(ev.id)
        out.append(
            EventOut(
                id=ev.id,
                external_id=ev.external_id,
                title=ev.title,
                description=ev.description,
                url=ev.url,
                starts_at=ev.starts_at,
                ends_at=ev.ends_at,
                registration_deadline=ev.registration_deadline,
                is_online=ev.is_online,
                has_prize=ev.has_prize,
                location=ev.location,
                direction=ev.direction,
                tags=ev.tags,
                source=ev.source,
                price=ev.price,
                deadline_burning=burning,
                is_it_event=_detect_it(ev.source, ev.direction, ev.tags, ev.title),
                user_status=part.status if part else None,
                user_role=part.role if part else None,
            )
        )
    return out


def my_events(db: Session, user: User) -> List[EventOut]:
    parts = db.scalars(
        select(EventParticipation).where(EventParticipation.user_id == user.id)
    ).all()
    if not parts:
        return []
    event_ids = [p.event_id for p in parts]
    events = db.scalars(select(CareerEvent).where(CareerEvent.id.in_(event_ids))).all()
    return attach_user_state(db, user, list(events))


def upsert_participation(
    db: Session,
    user: User,
    event_id: int,
    status: str,
    role: Optional[str],
    note: Optional[str],
) -> EventParticipation:
    part = db.scalar(
        select(EventParticipation)
        .where(EventParticipation.user_id == user.id)
        .where(EventParticipation.event_id == event_id)
    )
    if part is None:
        part = EventParticipation(user_id=user.id, event_id=event_id)
        db.add(part)
    part.status = status
    part.role = role
    part.note = note
    if status == "attended":
        part.completed_at = datetime.now()
    db.commit()
    db.refresh(part)
    return part


def remind_about_deadlines(
    db: Session, notifier: NotificationService
) -> int:
    now = datetime.now()
    days_targets = settings.deadline_remind_days_list
    sent = 0

    users = db.scalars(select(User)).all()
    for user in users:
        tokens = [t.token for t in user.notification_tokens]
        if not tokens:
            continue
        scored = relevant_events_for_user(db, user, only_upcoming=True, limit=50)
        for ev, score in scored:
            if score <= 0 or not ev.registration_deadline:
                continue
            delta_days = (ev.registration_deadline.date() - now.date()).days
            if delta_days in days_targets:
                payload = PushPayload(
                    title=f"Дедлайн через {delta_days} дн.",
                    body=ev.title,
                    data={"event_id": ev.id, "type": "deadline"},
                )
                sent += notifier.send_to_tokens(tokens, payload)
    return sent
