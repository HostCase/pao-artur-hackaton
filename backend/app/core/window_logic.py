from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import date, time
from datetime import datetime as dt
from typing import List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Building, Lesson, User
from app.services.etu import ETUClient, RawLesson
from app.services.kudago import KudaGoClient
from app.services.spblib import LibraryInfo, fetch_libraries
from app.services.wifi_spots import WifiSpot, fetch_wifi_spots
from app.services.yandex import GeoPoint, RouteInfo, YandexClient, _haversine_m

logger = logging.getLogger(__name__)

MIN_WINDOW_MIN = 120                                        
MIN_USEFUL_MIN_LIBRARY = 30                                                      
MIN_USEFUL_MIN_EVENT = 20                          
MAX_CANDIDATES_PER_TYPE = 5                                     
MAX_WIFI_ROUTE_CALLS = 10                                                    

                                         
_LETI = GeoPoint(lat=59.9722, lon=30.3223)


@dataclass
class WindowCandidate:
    type: str
    id: int
    title: str
    address: Optional[str]
    lat: float
    lon: float
    travel_min_to: int
    travel_min_back: int
    useful_min: int
    open_until: Optional[str] = None
    starts_at: Optional[dt] = None


@dataclass
class ScheduleWindow:
    starts_at: dt
    ends_at: dt
    duration_min: int
    from_building: Optional[Building]
    to_building: Optional[Building]
    candidates: List[WindowCandidate] = field(default_factory=list)


                                                                             
            
                                                                             

async def detect_windows(db: Session, user: User, day: date) -> List[ScheduleWindow]:
    """Находит окна >2 ч в расписании пользователя на день.

    Сначала проверяет локальную БД; если там пусто — запрашивает живой ETU API
    (так же, как делает /schedule/by-group).
    """
    if not user.etu_group:
        return []

    db_lessons = _lessons_for_day(db, user.etu_group, day)

    if db_lessons:
        active = [l for l in db_lessons if not l.is_cancelled]
        return _windows_from_db_lessons(active, db)
    else:
                                                       
        raw = await ETUClient().fetch_day_schedule(user.etu_group, day)
        return _windows_from_raw_lessons(raw, db)


def _windows_from_db_lessons(active: List[Lesson], db: Session) -> List[ScheduleWindow]:
    windows: List[ScheduleWindow] = []
    for prev, nxt in zip(active, active[1:]):
        gap_min = int((nxt.starts_at - prev.ends_at).total_seconds() / 60)
        if gap_min < MIN_WINDOW_MIN:
            continue
        windows.append(ScheduleWindow(
            starts_at=prev.ends_at,
            ends_at=nxt.starts_at,
            duration_min=gap_min,
            from_building=_get_building(db, prev.building_code),
            to_building=_get_building(db, nxt.building_code),
        ))
    return windows


def _windows_from_raw_lessons(raw: List[RawLesson], db: Session) -> List[ScheduleWindow]:
    active = [r for r in raw if not r.is_cancelled]
    windows: List[ScheduleWindow] = []
    for prev, nxt in zip(active, active[1:]):
        gap_min = int((nxt.starts_at - prev.ends_at).total_seconds() / 60)
        if gap_min < MIN_WINDOW_MIN:
            continue
        windows.append(ScheduleWindow(
            starts_at=prev.ends_at,
            ends_at=nxt.starts_at,
            duration_min=gap_min,
            from_building=_get_building(db, prev.building_code),
            to_building=_get_building(db, nxt.building_code),
        ))
    return windows


async def enrich_windows(windows: List[ScheduleWindow]) -> List[ScheduleWindow]:
    """Параллельно обогащает каждое окно кандидатами (библиотеки, Wi-Fi, события)."""
    if not windows:
        return windows

    yandex = YandexClient()

                                                                 
    libraries_raw, wifi_spots = await asyncio.gather(
        fetch_libraries(),
        fetch_wifi_spots(),
    )

                                                               
    libraries = await _geocode_missing(libraries_raw, yandex)

    enriched = await asyncio.gather(
        *[_enrich_window(w, libraries, wifi_spots, yandex) for w in windows]
    )
    return list(enriched)


                                                                             
                       
                                                                             

async def _enrich_window(
    window: ScheduleWindow,
    libraries: List[LibraryInfo],
    wifi_spots: List[WifiSpot],
    yandex: YandexClient,
) -> ScheduleWindow:
    origin = _origin(window)
    kudago = KudaGoClient()

    lib_cands, wifi_cands, event_cands = await asyncio.gather(
        _library_candidates(origin, window, libraries, yandex),
        _wifi_candidates(origin, window, wifi_spots, yandex),
        _event_candidates(origin, window, kudago, yandex),
    )

    window.candidates = lib_cands + wifi_cands + event_cands
    window.candidates.sort(key=lambda c: c.useful_min, reverse=True)
    return window


                                                                             
                    
                                                                             

async def _library_candidates(
    origin: GeoPoint,
    window: ScheduleWindow,
    libraries: List[LibraryInfo],
    yandex: YandexClient,
) -> List[WindowCandidate]:
    valid = [l for l in libraries if l.lat != 0.0]
    if not valid:
        return []

    dests = [GeoPoint(l.lat, l.lon) for l in valid]
    to_routes, back_routes = await _routes_parallel(origin, dests, yandex)

    results: List[WindowCandidate] = []
    for lib, r_to, r_back in zip(valid, to_routes, back_routes):
        if r_to is None or r_back is None:
            continue

        t_to   = max(1, r_to.duration_sec   // 60)
        t_back = max(1, r_back.duration_sec // 60)
        useful = window.duration_min - t_to - t_back

        if useful < MIN_USEFUL_MIN_LIBRARY:
            continue

                                                   
        if lib.open_until and not _is_open_until(lib.open_until, window.ends_at):
            continue

        results.append(WindowCandidate(
            type="library",
            id=lib.id,
            title=lib.title,
            address=lib.address,
            lat=lib.lat,
            lon=lib.lon,
            travel_min_to=t_to,
            travel_min_back=t_back,
            useful_min=useful,
            open_until=lib.open_until,
        ))

    results.sort(key=lambda c: c.useful_min, reverse=True)
    return results[:MAX_CANDIDATES_PER_TYPE]


                                                                             
                  
                                                                             

async def _wifi_candidates(
    origin: GeoPoint,
    window: ScheduleWindow,
    wifi_spots: List[WifiSpot],
    yandex: YandexClient,
) -> List[WindowCandidate]:
    valid = [s for s in wifi_spots if s.lat != 0.0]
    if not valid:
        return []

                                                             
    nearby = sorted(valid, key=lambda s: _haversine_m(origin.lat, origin.lon, s.lat, s.lon))
    nearby = nearby[:MAX_WIFI_ROUTE_CALLS]

    dests = [GeoPoint(s.lat, s.lon) for s in nearby]
    to_routes, back_routes = await _routes_parallel(origin, dests, yandex)

    results: List[WindowCandidate] = []
    for spot, r_to, r_back in zip(nearby, to_routes, back_routes):
        if r_to is None or r_back is None:
            continue

        t_to   = max(1, r_to.duration_sec   // 60)
        t_back = max(1, r_back.duration_sec // 60)
        useful = window.duration_min - t_to - t_back

        if useful < MIN_USEFUL_MIN_LIBRARY:
            continue

        results.append(WindowCandidate(
            type="wifi_spot",
            id=spot.id,
            title=spot.title,
            address=spot.address,
            lat=spot.lat,
            lon=spot.lon,
            travel_min_to=t_to,
            travel_min_back=t_back,
            useful_min=useful,
        ))

    results.sort(key=lambda c: c.useful_min, reverse=True)
    return results[:MAX_CANDIDATES_PER_TYPE]


                                                                             
                         
                                                                             

async def _event_candidates(
    origin: GeoPoint,
    window: ScheduleWindow,
    kudago: KudaGoClient,
    yandex: YandexClient,
) -> List[WindowCandidate]:
    events = await kudago.fetch_window_events(
        actual_since=window.starts_at,
        actual_until=window.ends_at,
    )
    if not events:
        return []

                                                 
    located: List[Tuple] = []                     
    for event in events:
        place  = event.raw.get("place") or {}
        coords = place.get("coords") or {}
        try:
            lat = float(coords.get("lat") or 0)
            lon = float(coords.get("lon") or 0)
        except (TypeError, ValueError):
            continue
        if lat and lon:
            located.append((event, lat, lon))

    if not located:
        return []

    dests = [GeoPoint(lat, lon) for _, lat, lon in located]
    to_routes, back_routes = await _routes_parallel(origin, dests, yandex)

    results: List[WindowCandidate] = []
    for (event, lat, lon), r_to, r_back in zip(located, to_routes, back_routes):
        if r_to is None or r_back is None:
            continue

        t_to   = max(1, r_to.duration_sec   // 60)
        t_back = max(1, r_back.duration_sec // 60)
        useful = window.duration_min - t_to - t_back

        if useful < MIN_USEFUL_MIN_EVENT:
            continue

                                                                                    
        if event.starts_at and event.starts_at > window.ends_at - _timedelta_min(t_back):
            continue

        try:
            event_id = int(event.external_id.replace("kudago_", ""))
        except ValueError:
            event_id = abs(hash(event.external_id)) % 10 ** 6

        place   = event.raw.get("place") or {}
        address = place.get("address") or place.get("title") or event.location

        results.append(WindowCandidate(
            type="kudago_event",
            id=event_id,
            title=event.title,
            address=address,
            lat=lat,
            lon=lon,
            travel_min_to=t_to,
            travel_min_back=t_back,
            useful_min=useful,
            starts_at=event.starts_at,
        ))

    results.sort(key=lambda c: c.useful_min, reverse=True)
    return results[:MAX_CANDIDATES_PER_TYPE]


                                                                             
         
                                                                             

async def _routes_parallel(
    origin: GeoPoint,
    dests: List[GeoPoint],
    yandex: YandexClient,
) -> Tuple[List[Optional[RouteInfo]], List[Optional[RouteInfo]]]:
    """Параллельно запрашивает маршруты туда и обратно для списка пунктов назначения."""
    if not dests:
        return [], []

    to_coros   = [yandex.route(origin, d, "walking") for d in dests]
    back_coros = [yandex.route(d, origin, "walking") for d in dests]

    all_results = await asyncio.gather(*to_coros, *back_coros, return_exceptions=True)
    n = len(dests)
    to_results   = [r if not isinstance(r, Exception) else None for r in all_results[:n]]
    back_results = [r if not isinstance(r, Exception) else None for r in all_results[n:]]
    return to_results, back_results


async def _geocode_missing(libs: List[LibraryInfo], yandex: YandexClient) -> List[LibraryInfo]:
    """Геокодирует библиотеки без координат (lat == 0) пакетно."""
    need_geocode = [(i, lib) for i, lib in enumerate(libs) if lib.lat == 0.0 and lib.address]
    if not need_geocode:
        return [l for l in libs if l.lat != 0.0]

    points = await asyncio.gather(
        *[yandex.geocode(lib.address) for _, lib in need_geocode],
        return_exceptions=True,
    )
    for (i, lib), pt in zip(need_geocode, points):
        if pt and not isinstance(pt, Exception):
            libs[i].lat = pt.lat
            libs[i].lon = pt.lon

    return [l for l in libs if l.lat != 0.0]


def _origin(window: ScheduleWindow) -> GeoPoint:
    if window.from_building:
        return GeoPoint(window.from_building.lat, window.from_building.lon)
    return _LETI


def _is_open_until(open_until: str, window_end: dt) -> bool:
    """True если библиотека работает до конца окна."""
    try:
        h, m = map(int, open_until.split(":"))
        close = time(h, m)
        return window_end.time() <= close
    except Exception:
        return True                                           


def _timedelta_min(minutes: int):
    from datetime import timedelta
    return timedelta(minutes=minutes)


def _lessons_for_day(db: Session, group: str, day: date) -> List[Lesson]:
    from datetime import datetime, time
    start = datetime.combine(day, time.min)
    end   = datetime.combine(day, time.max)
    return list(db.scalars(
        select(Lesson)
        .where(Lesson.etu_group == group)
        .where(Lesson.starts_at >= start)
        .where(Lesson.starts_at <= end)
        .order_by(Lesson.starts_at.asc())
    ).all())


def _get_building(db: Session, code: Optional[str]) -> Optional[Building]:
    if not code:
        return None
    return db.scalar(select(Building).where(Building.code == code))
