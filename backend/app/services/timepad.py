from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

# Timepad category IDs for IT events
# 452 = "Интернет и технологии", 376 = "Наука", 374 = "Образование"
IT_CATEGORY_IDS = [452, 376, 374]


@dataclass
class RawTimepadEvent:
    external_id: str
    title: str
    description: Optional[str]
    url: Optional[str]
    starts_at: Optional[datetime]
    ends_at: Optional[datetime]
    registration_deadline: Optional[datetime]
    is_online: bool
    location: Optional[str]
    price: Optional[str]
    tags: Optional[str]
    raw: dict


class TimepadClient:
    def __init__(self, base_url: Optional[str] = None, token: Optional[str] = None):
        s = get_settings()
        self.base_url = (base_url or s.timepad_api_base).rstrip("/")
        self.token = token or s.timepad_api_token or ""

    async def fetch_events(self, limit: int = 200) -> List[RawTimepadEvent]:
        results: List[RawTimepadEvent] = []
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        params = {
            "cities": "Saint-Petersburg",
            "category_ids": ",".join(str(c) for c in IT_CATEGORY_IDS),
            "sort": "+starts_at",
            "limit": min(limit, 100),
            "access_statuses": "public,link_required",
            "starts_min": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "fields": (
                "id,name,description_short,description_html,url,"
                "starts_at,ends_at,location,categories,ticket_types,"
                "is_registration_open,organization,poster_image"
            ),
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                skip = 0
                while len(results) < limit:
                    params["skip"] = skip
                    r = await client.get(
                        f"{self.base_url}/events",
                        params=params,
                        headers=headers,
                    )
                    r.raise_for_status()
                    payload = r.json()
                    items = payload.get("values") or []
                    if not items:
                        break
                    for item in items:
                        try:
                            results.append(self._parse_one(item))
                        except Exception as exc:
                            logger.debug("Timepad skip malformed event: %s", exc)
                    if len(items) < params["limit"]:
                        break
                    skip += params["limit"]
        except Exception as exc:
            logger.warning("Timepad fetch failed: %s", exc)

        return results[:limit]

    @staticmethod
    def _parse_one(item: dict) -> RawTimepadEvent:
        ticket_types = item.get("ticket_types") or []
        price = _extract_price(ticket_types)

        location_obj = item.get("location") or {}
        city = location_obj.get("city") or ""
        address = location_obj.get("address") or ""
        location = ", ".join(filter(None, [city, address])) or None

        is_online = _is_online(location_obj, item)

        categories = item.get("categories") or []
        tag_names = [c.get("name", "") for c in categories if c.get("name")]
        tags_str = ",".join(tag_names) if tag_names else None

        desc_html = item.get("description_html") or item.get("description_short") or ""
        description = _strip_html(desc_html) or None

        reg_data = item.get("registration_data") or {}
        deadline = _parse_dt(reg_data.get("deadline"))

        return RawTimepadEvent(
            external_id=f"timepad_{item['id']}",
            title=item.get("name") or "—",
            description=description,
            url=item.get("url"),
            starts_at=_parse_dt(item.get("starts_at")),
            ends_at=_parse_dt(item.get("ends_at")),
            registration_deadline=deadline,
            is_online=is_online,
            location=location,
            price=price,
            tags=tags_str,
            raw=item,
        )


def _extract_price(ticket_types: list) -> Optional[str]:
    if not ticket_types:
        return None
    prices = []
    for t in ticket_types:
        price_obj = t.get("price") or {}
        value = price_obj.get("value")
        if value is None:
            continue
        if value == 0:
            prices.append("Бесплатно")
        else:
            currency = price_obj.get("currency") or "RUB"
            symbol = "₽" if currency == "RUB" else currency
            prices.append(f"{int(value)} {symbol}")
    if not prices:
        return None
    unique = list(dict.fromkeys(prices))
    if len(unique) == 1:
        return unique[0]
    # Multiple ticket types — show range
    non_free = [p for p in unique if p != "Бесплатно"]
    if not non_free:
        return "Бесплатно"
    return " / ".join(unique[:3])


def _is_online(location_obj: dict, item: dict) -> bool:
    city = (location_obj.get("city") or "").lower()
    address = (location_obj.get("address") or "").lower()
    online_keywords = ("онлайн", "online", "трансляц", "zoom", "discord", "telegram")
    return any(kw in city or kw in address for kw in online_keywords)


def _parse_dt(value) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except Exception:
        return None


def _strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).strip()
