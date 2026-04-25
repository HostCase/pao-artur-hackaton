from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class RawCareerEvent:
    external_id: str
    title: str
    description: Optional[str]
    url: Optional[str]
    starts_at: Optional[datetime]
    ends_at: Optional[datetime]
    registration_deadline: Optional[datetime]
    is_online: bool
    has_prize: bool
    location: Optional[str]
    direction: Optional[str]
    tags: Optional[str]
    raw: dict


class ResearchInSpbClient:
    def __init__(self, base_url: Optional[str] = None):
        s = get_settings()
        self.base_url = (base_url or s.researchinspb_api_base).rstrip("/")

    async def fetch_events(self, limit: int = 500) -> List[RawCareerEvent]:
        url = f"{self.base_url}/event/"
        params = {"limit": limit}
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                r = await client.get(url, params=params)
                r.raise_for_status()
                payload = r.json()
        except Exception as exc:
            logger.warning("researchinspb fetch failed: %s", exc)
            return []

        items = payload.get("results") if isinstance(payload, dict) else payload
        if not items:
            return []
        return [self._parse_one(it) for it in items if it]

    @staticmethod
    def _parse_one(item: dict) -> RawCareerEvent:
        tags = item.get("tags") or []
        if isinstance(tags, list):
            tags_str = ",".join(str(t) for t in tags)
        else:
            tags_str = str(tags)
        return RawCareerEvent(
            external_id=str(item.get("id") or item.get("uuid") or item.get("slug")),
            title=item.get("title") or item.get("name") or "—",
            description=item.get("description") or item.get("about"),
            url=item.get("url") or item.get("link"),
            starts_at=_parse_dt(item.get("date_start") or item.get("starts_at")),
            ends_at=_parse_dt(item.get("date_end") or item.get("ends_at")),
            registration_deadline=_parse_dt(
                item.get("registration_deadline") or item.get("deadline")
            ),
            is_online=bool(item.get("is_online") or item.get("online")),
            has_prize=bool(item.get("prize_fund") or item.get("has_prize")),
            location=item.get("location") or item.get("city"),
            direction=item.get("direction") or item.get("category"),
            tags=tags_str,
            raw=item,
        )


def _parse_dt(value) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except Exception:
        return None
