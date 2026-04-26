from __future__ import annotations

import asyncio
import math
from datetime import date, datetime, timedelta
from typing import Iterable, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Building, Lesson, ScheduleSnapshot, User
from app.schemas.schedule import DayBanner, DayScheduleOut, HomeRouteOut, LessonOut, PublicDayScheduleOut, PublicLessonOut, ToUniRouteOut, TransitionInfo, WeekScheduleOut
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


async def build_day_schedule(
    db: Session,
    user: User,
    day: date,
    yandex: Optional[YandexClient] = None,
) -> DayScheduleOut:
    if not user.etu_group:
        return DayScheduleOut(date=day, lessons=[], banner=DayBanner(text="Группа не указана"))

    raw_lessons = await ETUClient().fetch_day_schedule(user.etu_group, day)

    active = [l for l in raw_lessons if not l.is_cancelled]
    yandex = yandex or YandexClient()

    transitions = await _calc_transitions(db, active, yandex)
    banner = await _calc_leave_banner(db, user, active, yandex)

    return DayScheduleOut(
        date=day,
        lessons=[_raw_to_lesson_out(l) for l in raw_lessons],
        transitions=transitions,
        banner=banner,
    )


def _raw_to_lesson_out(raw: RawLesson) -> LessonOut:
    return LessonOut(
        subject=raw.subject,
        kind=raw.kind,
        teacher=raw.teacher,
        starts_at=raw.starts_at,
        ends_at=raw.ends_at,
        building_code=raw.building_code,
        room=raw.room,
        is_cancelled=raw.is_cancelled,
    )


async def build_week_schedule(
    db: Session,
    user: User,
    week_start: date,
    yandex: Optional[YandexClient] = None,
) -> WeekScheduleOut:
    yandex = yandex or YandexClient()
    days = await asyncio.gather(*[
        build_day_schedule(db, user, week_start + timedelta(days=i), yandex)
        for i in range(7)
    ])
    return WeekScheduleOut(week_start=week_start, days=list(days))


async def _calc_transitions(
    db: Session, lessons: List[RawLesson], yandex: YandexClient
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


_LETI_MAIN = GeoPoint(lat=59.9722, lon=30.3223)
_LETI_MAIN_ADDRESS = "ул. Профессора Попова, 5, Санкт-Петербург"

# Хардкод координат общежитий ЛЭТИ — работают без ключа Яндекса
_KNOWN_ADDRESSES: list[tuple[str, GeoPoint]] = [
    ("1-й муринский проспект, 1",      GeoPoint(60.0012, 30.3418)),
    ("студенческая улица, 3",          GeoPoint(60.0014, 30.3421)),
    ("набережная реки карповки, 34",   GeoPoint(59.9727, 30.3080)),
    ("проспект испытателей, 10",       GeoPoint(60.0028, 30.2536)),
    ("торжковская улица, 15",          GeoPoint(59.9962, 30.3177)),
    ("новоизмайловский проспект, 16",  GeoPoint(59.8684, 30.3076)),
    ("кузнецовская улица, 9",          GeoPoint(59.8698, 30.3112)),
]


def _lookup_known_address(address: str) -> Optional[GeoPoint]:
    """Ищет адрес в хардкод-таблице (без ключа Яндекса)."""
    normalized = address.lower().strip()
    for pattern, point in _KNOWN_ADDRESSES:
        if pattern in normalized:
            return point
    return None


async def build_home_route(
    db: Session,
    user: User,
    day: date,
    yandex: Optional[YandexClient] = None,
) -> Optional[HomeRouteOut]:
    """Маршрут от последнего корпуса дня до домашнего адреса пользователя."""
    if not user.home_address:
        return None

    yandex = yandex or YandexClient()

    # Определяем координаты дома: профиль → хардкод → Петербург геокодер → Яндекс
    home: Optional[GeoPoint] = None
    if user.home_lat is not None and user.home_lon is not None:
        home = GeoPoint(user.home_lat, user.home_lon)
    if home is None:
        home = _lookup_known_address(user.home_address)
    if home is None:
        from app.services import petersburg_geo
        home = await petersburg_geo.geocode(user.home_address)

    # Определяем откуда едем: последний корпус дня или главный ЛЭТИ
    origin = _LETI_MAIN
    from_address = _LETI_MAIN_ADDRESS
    if user.etu_group:
        try:
            raw_lessons = await ETUClient().fetch_day_schedule(user.etu_group, day)
            in_person = [l for l in raw_lessons if not l.is_cancelled and not l.is_distant and not l.is_online]
            if not in_person:
                return None
            last = in_person[-1]
            if last.building_code:
                building = _building(db, last.building_code)
                if building:
                    origin = GeoPoint(building.lat, building.lon)
                    from_address = building.address
        except Exception:
            pass  # Если расписание недоступно — едем от главного корпуса

    if home is None:
        return None

    maps_url = _yandex_route_url(origin, home)

    route = await yandex.route(origin, home, mode="transit")
    travel_min = max(1, math.ceil(route.duration_sec / 60)) if route else None
    distance_m = route.distance_m if route else None
    is_estimate = route.is_estimate if route else False

    return HomeRouteOut(
        travel_minutes=travel_min,
        distance_m=distance_m,
        is_estimate=is_estimate,
        from_address=from_address,
        maps_url=maps_url,
    )


async def build_to_uni_route(
    db: Session,
    user: User,
    day: date,
    yandex: Optional[YandexClient] = None,
) -> Optional[ToUniRouteOut]:
    """Маршрут от домашнего адреса до корпуса первой пары."""
    if not user.home_address:
        return None

    yandex = yandex or YandexClient()

    home: Optional[GeoPoint] = None
    if user.home_lat is not None and user.home_lon is not None:
        home = GeoPoint(user.home_lat, user.home_lon)
    if home is None:
        home = _lookup_known_address(user.home_address)
    if home is None:
        from app.services import petersburg_geo
        home = await petersburg_geo.geocode(user.home_address)

    if home is None:
        return None

    # Определяем куда едем: первый корпус дня или главный ЛЭТИ
    destination = _LETI_MAIN
    to_address = _LETI_MAIN_ADDRESS
    first_lesson_at: Optional[datetime] = None
    if user.etu_group:
        try:
            raw_lessons = await ETUClient().fetch_day_schedule(user.etu_group, day)
            in_person = [l for l in raw_lessons if not l.is_cancelled and not l.is_distant and not l.is_online]
            if not in_person:
                return None
            first = in_person[0]
            first_lesson_at = first.starts_at
            if first.building_code:
                building = _building(db, first.building_code)
                if building:
                    destination = GeoPoint(building.lat, building.lon)
                    to_address = building.address
        except Exception:
            pass

    maps_url = _yandex_route_url(home, destination)

    route = await yandex.route(home, destination, mode="transit")
    travel_min = max(1, math.ceil(route.duration_sec / 60)) if route else None
    distance_m = route.distance_m if route else None
    is_estimate = route.is_estimate if route else False

    leave_at: Optional[datetime] = None
    if travel_min is not None and first_lesson_at is not None:
        leave_at = first_lesson_at - timedelta(minutes=travel_min + user.leave_buffer_minutes)

    return ToUniRouteOut(
        travel_minutes=travel_min,
        distance_m=distance_m,
        is_estimate=is_estimate,
        to_address=to_address,
        maps_url=maps_url,
        leave_at=leave_at,
        first_lesson_at=first_lesson_at,
    )


async def _route_minutes(
    yandex: YandexClient, frm: GeoPoint, to: GeoPoint
) -> Optional[int]:
    route = await yandex.route(frm, to, mode="transit")
    if not route:
        return None
    return max(1, math.ceil(route.duration_sec / 60))


async def _calc_leave_banner(
    db: Session, user: User, lessons: List[RawLesson], yandex: YandexClient
) -> Optional[DayBanner]:
    if not lessons:
        return None
    first = lessons[0]
    fallback = DayBanner(text=f"Первая пара в {first.starts_at.strftime('%H:%M')}")

    if user.home_lat is None or user.home_lon is None:
        return fallback

    home = GeoPoint(user.home_lat, user.home_lon)

    leave_at: Optional[datetime] = None
    travel_min: Optional[int] = None
    text = fallback.text
    if first.building_code:
        first_building = _building(db, first.building_code)
        if first_building:
            travel_min = await _route_minutes(
                yandex, home, GeoPoint(first_building.lat, first_building.lon)
            )
            if travel_min is not None:
                leave_at = first.starts_at - timedelta(
                    minutes=travel_min + user.leave_buffer_minutes
                )
                text = f"Выходи в {leave_at.strftime('%H:%M')} (~{travel_min} мин в пути)"

    arrive_home_at: Optional[datetime] = None
    home_travel_min: Optional[int] = None
    home_text: Optional[str] = None
    last = lessons[-1]
    if last.building_code:
        last_building = _building(db, last.building_code)
        if last_building:
            home_travel_min = await _route_minutes(
                yandex, GeoPoint(last_building.lat, last_building.lon), home
            )
            if home_travel_min is not None:
                arrive_home_at = last.ends_at + timedelta(minutes=home_travel_min)
                home_text = (
                    f"Будешь дома примерно в {arrive_home_at.strftime('%H:%M')} "
                    f"(~{home_travel_min} мин в пути)"
                )

    return DayBanner(
        leave_at=leave_at,
        travel_minutes=travel_min,
        text=text,
        arrive_home_at=arrive_home_at,
        home_travel_minutes=home_travel_min,
        home_text=home_text,
    )


def _building(db: Session, code: str) -> Optional[Building]:
    return db.scalar(select(Building).where(Building.code == code))


def _yandex_route_url(
    from_pt: GeoPoint,
    to_pt: GeoPoint,
    mode: str = "mt",
) -> str:
    rtext = f"{from_pt.lat:.6f},{from_pt.lon:.6f}~{to_pt.lat:.6f},{to_pt.lon:.6f}"
    return f"https://yandex.ru/maps/?rtext={rtext}&rtt={mode}"


