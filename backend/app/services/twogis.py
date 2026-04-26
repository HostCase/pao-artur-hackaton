from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List, Optional

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

_QUERIES = ["антикафе", "коворкинг", "кафе"]


@dataclass
class TwoGisPlace:
    external_id: str
    title: str
    address: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    schedule: Optional[str]
    phone: Optional[str]
    rubrics: Optional[str]


class TwoGisClient:
    BASE_URL = "https://catalog.api.2gis.com/3.0/items"

    def __init__(self):
        self.api_key = get_settings().twogis_api_key

    async def fetch_places(self, lat: float, lon: float, radius_m: int) -> List[TwoGisPlace]:
        seen: set = set()
        results: List[TwoGisPlace] = []

        async with httpx.AsyncClient(timeout=15.0) as client:
            for query in _QUERIES:
                try:
                    params = {
                        "q": query,
                        "location": f"{lon},{lat}",                 
                        "radius": radius_m,
                        "key": self.api_key,
                                                                                     
                                                                                       
                        "fields": "items.point,items.address",
                                                                                              
                        "page_size": 10,
                        "lang": "ru",
                    }
                    r = await client.get(self.BASE_URL, params=params)
                    r.raise_for_status()
                    items = (r.json().get("result") or {}).get("items") or []
                    for item in items:
                        item_id = str(item.get("id", ""))
                        if item_id in seen:
                            continue
                        seen.add(item_id)
                        try:
                            place = _parse(item)
                                                                                         
                            if place.lat is not None and place.lon is not None:
                                if _distance_m(lat, lon, place.lat, place.lon) > radius_m:
                                    continue
                            results.append(place)
                        except Exception as exc:
                            logger.debug("2GIS skip item: %s", exc)
                except Exception as exc:
                    logger.warning("2GIS fetch failed for %r: %s", query, exc)

        return results


def _parse(item: dict) -> TwoGisPlace:
    point = item.get("point") or {}
    addr = item.get("address") or {}

    schedule_str: Optional[str] = None
    schedule_raw = item.get("schedule") or {}
    if schedule_raw:
        parts = []
        for day, info in schedule_raw.items():
            if isinstance(info, dict):
                hours = info.get("working_hours") or []
                if hours:
                    h = hours[0]
                    parts.append(f"{day}: {h.get('from', '')}-{h.get('to', '')}")
        schedule_str = "; ".join(parts) or None

    phone: Optional[str] = None
    for group in item.get("contact_groups") or []:
        for contact in group.get("contacts") or []:
            if contact.get("type") == "phone":
                phone = contact.get("value")
                break
        if phone:
            break

    rubrics = (
        ",".join(r.get("name", "") for r in (item.get("rubrics") or []) if r.get("name"))
        or None
    )

    lat = point.get("lat")
    lon = point.get("lon")

    return TwoGisPlace(
        external_id=f"2gis_{item.get('id', '')}",
        title=item.get("name") or "—",
        address=addr.get("name"),
        lat=float(lat) if lat is not None else None,
        lon=float(lon) if lon is not None else None,
        schedule=schedule_str,
        phone=phone,
        rubrics=rubrics,
    )


def _distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    from math import asin, cos, radians, sin, sqrt
    r = 6371000.0
    p1, p2 = radians(lat1), radians(lat2)
    dp, dl = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dp / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return 2 * r * asin(sqrt(a))
