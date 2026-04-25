from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Iterable, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Building, Lesson, ScheduleSnapshot, User
from app.schemas.schedule import DayBanner, DayScheduleOut, LessonOut, PublicDayScheduleOut, PublicLessonOut, TransitionInfo, WeekScheduleOut
from app.services.etu import ETUClient, RawLesson
from app.services.notifications import NotificationService, PushPayload
from app.services.yandex import GeoPoint, YandexClient

settings = get_settings()


async def refresh_group_schedule(
    db: Session,
    group: str,
    notifier: Optional[NotificationService] = None,
) -> List[Lesson]:
    client = ETUClient()
    raw = await client.fetch_group_schedule(group)
    if not raw:
        return list(db.scalars(select(Lesson).where(Lesson.etu_group == group)).all())

    existing = {
        l.etu_lesson_id: l for l in db.scalars(select(Lesson).where(Lesson.etu_group == group))
    }

    changes: List[Tuple[str, Lesson]] = []
    seen_ids = set()

    for item in raw:
        seen_ids.add(item.etu_lesson_id)
        fp = item.fingerprint()
        prev = existing.get(item.etu_lesson_id)
        if prev is None:
            lesson = _to_model(group, item, fp)
            db.add(lesson)
            changes.append(("created", lesson))
            continue
        if prev.fingerprint != fp:
            cancelled_now = item.is_cancelled and not prev.is_cancelled
            room_changed = (prev.room or "") != (item.room or "") or (
                prev.building_code or ""
            ) != (item.building_code or "")
            _apply_changes(prev, item, fp)
            if cancelled_now:
                changes.append(("cancelled", prev))
            elif room_changed:
                changes.append(("room_changed", prev))
            else:
                changes.append(("updated", prev))

    for lesson_id, lesson in existing.items():
        if lesson_id not in seen_ids and not lesson.is_cancelled:
            lesson.is_cancelled = True
            changes.append(("cancelled", lesson))

    db.add(ScheduleSnapshot(etu_group=group, raw_hash=_snapshot_hash(raw)))
    db.commit()

    if notifier and changes:
        _notify_changes(db, group, changes, notifier)

    return list(db.scalars(select(Lesson).where(Lesson.etu_group == group)).all())


def _to_model(group: str, raw: RawLesson, fp: str) -> Lesson:
    return Lesson(
        etu_group=group,
        etu_lesson_id=raw.etu_lesson_id,
        subject=raw.subject,
        kind=raw.kind,
        teacher=raw.teacher,
        starts_at=raw.starts_at,
        ends_at=raw.ends_at,
        building_code=raw.building_code,
        room=raw.room,
        is_cancelled=raw.is_cancelled,
        fingerprint=fp,
    )


def _apply_changes(prev: Lesson, raw: RawLesson, fp: str) -> None:
    prev.subject = raw.subject
    prev.kind = raw.kind
    prev.teacher = raw.teacher
    prev.starts_at = raw.starts_at
    prev.ends_at = raw.ends_at
    prev.building_code = raw.building_code
    prev.room = raw.room
    prev.is_cancelled = raw.is_cancelled
    prev.fingerprint = fp


def _snapshot_hash(items: Iterable[RawLesson]) -> str:
    import hashlib

    h = hashlib.sha256()
    for it in sorted(items, key=lambda x: x.etu_lesson_id):
        h.update(it.fingerprint().encode())
    return h.hexdigest()


def _notify_changes(
    db: Session,
    group: str,
    changes: List[Tuple[str, Lesson]],
    notifier: NotificationService,
) -> None:
    users = db.scalars(select(User).where(User.etu_group == group)).all()
    if not users:
        return
    tokens: List[str] = []
    for u in users:
        tokens.extend(t.token for t in u.notification_tokens)
    if not tokens:
        return

    for kind, lesson in changes:
        if kind == "cancelled":
            payload = PushPayload(
                title="Пара отменена",
                body=f"{lesson.subject} в {lesson.starts_at.strftime('%H:%M %d.%m')} отменена",
                data={"lesson_id": lesson.id, "type": "cancelled"},
            )
        elif kind == "room_changed":
            payload = PushPayload(
                title="Аудитория изменена",
                body=f"{lesson.subject}: теперь {lesson.building_code or ''} {lesson.room or ''}",
                data={"lesson_id": lesson.id, "type": "room_changed"},
            )
        else:
            continue
        notifier.send_to_tokens(tokens, payload)


async def build_day_schedule_for_group(db: Session, group: str, day: date) -> PublicDayScheduleOut:
    client = ETUClient()
    raw_lessons = await client.fetch_day_schedule(group, day)

    items: List[PublicLessonOut] = []
    for raw in raw_lessons:
        building = _building(db, raw.building_code) if raw.building_code else None
        items.append(PublicLessonOut(
            subject=raw.subject,
            kind=raw.kind,
            teacher=raw.teacher,
            starts_at=raw.starts_at,
            ends_at=raw.ends_at,
            room=raw.room,
            building_code=raw.building_code,
            building_lat=building.lat if building else None,
            building_lon=building.lon if building else None,
            is_distant=raw.is_distant,
            is_online=raw.is_online,
        ))

    return PublicDayScheduleOut(date=day, lessons=items)


def lessons_for_day(db: Session, group: str, day: date) -> List[Lesson]:
    start = datetime.combine(day, time.min)
    end = datetime.combine(day, time.max)
    stmt = (
        select(Lesson)
        .where(Lesson.etu_group == group)
        .where(Lesson.starts_at >= start)
        .where(Lesson.starts_at <= end)
        .order_by(Lesson.starts_at.asc())
    )
    return list(db.scalars(stmt).all())


async def build_day_schedule(
    db: Session,
    user: User,
    day: date,
    yandex: Optional[YandexClient] = None,
) -> DayScheduleOut:
    if not user.etu_group:
        return DayScheduleOut(date=day, lessons=[], banner=DayBanner(text="Группа не указана"))

    lessons = lessons_for_day(db, user.etu_group, day)

    if not lessons:
        # БД пустая для этого дня — тянем из ETU API и кэшируем
        raw = await ETUClient().fetch_day_schedule(user.etu_group, day)
        if raw:
            _cache_raw_lessons(db, user.etu_group, raw)
            lessons = lessons_for_day(db, user.etu_group, day)

    active = [l for l in lessons if not l.is_cancelled]
    yandex = yandex or YandexClient()

    transitions = await _calc_transitions(db, active, yandex)
    banner = await _calc_leave_banner(db, user, active, yandex)

    return DayScheduleOut(
        date=day,
        lessons=[LessonOut.model_validate(l) for l in lessons],
        transitions=transitions,
        banner=banner,
    )


async def build_week_schedule(
    db: Session,
    user: User,
    week_start: date,
    yandex: Optional[YandexClient] = None,
) -> WeekScheduleOut:
    days: List[DayScheduleOut] = []
    for i in range(7):
        days.append(await build_day_schedule(db, user, week_start + timedelta(days=i), yandex))
    return WeekScheduleOut(week_start=week_start, days=days)


async def _calc_transitions(
    db: Session, lessons: List[Lesson], yandex: YandexClient
) -> List[TransitionInfo]:
    out: List[TransitionInfo] = []
    for prev, nxt in zip(lessons, lessons[1:]):
        if not prev.building_code or not nxt.building_code:
            continue
        if prev.building_code == nxt.building_code:
            continue
        b_from = _building(db, prev.building_code)
        b_to = _building(db, nxt.building_code)
        if not b_from or not b_to:
            continue
        route = await yandex.route(
            GeoPoint(b_from.lat, b_from.lon),
            GeoPoint(b_to.lat, b_to.lon),
            mode="walking",
        )
        if not route:
            continue
        out.append(
            TransitionInfo(
                from_building=prev.building_code,
                to_building=nxt.building_code,
                minutes=max(1, route.duration_sec // 60),
                distance_m=route.distance_m,
            )
        )
    return out


async def _calc_leave_banner(
    db: Session, user: User, lessons: List[Lesson], yandex: YandexClient
) -> Optional[DayBanner]:
    if not lessons:
        return None
    first = lessons[0]
    if user.home_lat is None or user.home_lon is None:
        return DayBanner(text=f"Первая пара в {first.starts_at.strftime('%H:%M')}")
    if not first.building_code:
        return DayBanner(text=f"Первая пара в {first.starts_at.strftime('%H:%M')}")
    building = _building(db, first.building_code)
    if not building:
        return DayBanner(text=f"Первая пара в {first.starts_at.strftime('%H:%M')}")

    route = await yandex.route(
        GeoPoint(user.home_lat, user.home_lon),
        GeoPoint(building.lat, building.lon),
        mode="transit",
    )
    if not route:
        return DayBanner(text=f"Первая пара в {first.starts_at.strftime('%H:%M')}")

    travel_min = max(1, route.duration_sec // 60)
    leave_at = first.starts_at - timedelta(minutes=travel_min + user.leave_buffer_minutes)
    return DayBanner(
        leave_at=leave_at,
        travel_minutes=travel_min,
        text=f"Выходи в {leave_at.strftime('%H:%M')} (~{travel_min} мин в пути)",
    )


def _building(db: Session, code: str) -> Optional[Building]:
    return db.scalar(select(Building).where(Building.code == code))


def _cache_raw_lessons(db: Session, group: str, raw: List[RawLesson]) -> None:
    """Сохраняет уроки из ETU API в БД (insert-or-ignore по etu_lesson_id + group)."""
    from sqlalchemy.dialects.sqlite import insert as sqlite_insert

    existing_ids = {
        row[0] for row in db.execute(
            select(Lesson.etu_lesson_id).where(Lesson.etu_group == group)
        )
    }
    for item in raw:
        if item.etu_lesson_id in existing_ids:
            continue
        db.add(_to_model(group, item, item.fingerprint()))

    try:
        db.commit()
    except Exception:
        db.rollback()
