from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

# KudaGo categories-slugs периодически меняются и могут ломать запрос 400.
# Поэтому получаем актуальные события по СПб и фильтруем релевантные локально.
CAREER_KEYWORDS = (
    "лекц",
    "конференц",
    "воркшоп",
    "мастер-класс",
    "хакатон",
    "карьер",
    "бизнес",
    "наук",
    "тех",
    "образован",
    "it",
    "ai",
    "стажиров",
)

# Категории для свободного времени: выставки, экскурсии, показы
WINDOW_CATEGORIES = "exhibition,cinema,tour,performance,show,education,science"


@dataclass
class RawKudaGoEvent:
    external_id: str
    title: str
    description: Optional[str]
    url: Optional[str]
    starts_at: Optional[datetime]
    ends_at: Optional[datetime]
    is_online: bool
    is_free: bool
    location: Optional[str]
    tags: Optional[str]
    raw: dict


class KudaGoClient:
    BASE_URL = "https://kudago.com/public-api/v1.4"

    def __init__(self, base_url: Optional[str] = None):
        s = get_settings()
        self.base_url = (base_url or getattr(s, "kudago_api_base", self.BASE_URL)).rstrip("/")

    async def fetch_events(
        self,
        pages: int = 3,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_m: Optional[int] = None,
    ) -> List[RawKudaGoEvent]:
        """Загружает карьерно-релевантные события из KudaGo (СПб).

        Если переданы lat/lon/radius_m — возвращает события в заданном радиусе.
        """
        results: List[RawKudaGoEvent] = []
        params: dict = {
            "location": "spb",
            "lang": "ru",
            "expand": "place,tags",
            "fields": "id,title,description,dates,place,tags,price,is_free,site_url",
            "page_size": 100,
            "actual_since": int(datetime.now().timestamp()),
        }
        if lat is not None and lon is not None and radius_m is not None:
            params["lat"] = lat
            params["lon"] = lon
            params["radius"] = radius_m
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                for page in range(1, pages + 1):
                    params["page"] = page
                    r = await client.get(f"{self.base_url}/events/", params=params)
                    r.raise_for_status()
                    payload = r.json()
                    items = payload.get("results", [])
                    if not items:
                        break
                    for item in items:
                        try:
                            parsed = self._parse_one(item)
                            if _is_career_relevant(parsed):
                                results.append(parsed)
                        except Exception as exc:
                            logger.debug("KudaGo skip malformed event: %s", exc)
                    if not payload.get("next"):
                        break
        except Exception as exc:
            logger.warning("KudaGo fetch failed: %s", exc)
        return results

    async def fetch_window_events(
        self,
        actual_since: datetime,
        actual_until: datetime,
    ) -> List[RawKudaGoEvent]:
        """Загружает события КудаГо, которые начинаются в заданном интервале (для окна в расписании).

        Возвращает только физические события с координатами места.
        """
        results: List[RawKudaGoEvent] = []
        params = {
            "location": "spb",
            "lang": "ru",
            "categories": WINDOW_CATEGORIES,
            "expand": "place,tags",
            "fields": "id,title,description,dates,place,tags,price,is_free,site_url",
            "page_size": 50,
            "actual_since": int(actual_since.timestamp()),
            "actual_before": int(actual_until.timestamp()),
        }
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                r = await client.get(f"{self.base_url}/events/", params=params)
                r.raise_for_status()
                for item in r.json().get("results", []):
                    try:
                        event = self._parse_one(item)
                        # Only keep events with a physical location and coords
                        place = item.get("place") or {}
                        coords = place.get("coords") or {}
                        if coords.get("lat") and coords.get("lon"):
                            results.append(event)
                    except Exception as exc:
                        logger.debug("KudaGo window event skip: %s", exc)
        except Exception as exc:
            logger.warning("KudaGo fetch_window_events failed: %s", exc)
        return results

    @staticmethod
    def _parse_one(item: dict) -> RawKudaGoEvent:
        dates = item.get("dates") or []
        starts_at: Optional[datetime] = None
        ends_at: Optional[datetime] = None
        if dates:
            first = dates[0]
            starts_at = _from_ts(first.get("start"))
            ends_at = _from_ts(first.get("end"))

        place = item.get("place") or {}
        location = place.get("address") or place.get("title")

        tags_raw = item.get("tags") or []
        if isinstance(tags_raw, list):
            tags_str = ",".join(
                t.get("slug", t) if isinstance(t, dict) else str(t)
                for t in tags_raw
            )
        else:
            tags_str = str(tags_raw)

        return RawKudaGoEvent(
            external_id=f"kudago_{item['id']}",
            title=item.get("title") or "—",
            description=_strip_html(item.get("description") or ""),
            url=item.get("site_url"),
            starts_at=starts_at,
            ends_at=ends_at,
            is_online=False,
            is_free=bool(item.get("is_free")),
            location=location,
            tags=tags_str or None,
            raw=item,
        )


def _from_ts(value) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromtimestamp(int(value))
    except Exception:
        return None


def _strip_html(text: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", text).strip()


def _is_career_relevant(event: RawKudaGoEvent) -> bool:
    haystack = " ".join(
        filter(None, [event.title, event.description or "", event.tags or "", event.location or ""])
    ).lower()
    return any(keyword in haystack for keyword in CAREER_KEYWORDS)
