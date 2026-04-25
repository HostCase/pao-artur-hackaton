from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class RawLesson:
    etu_lesson_id: str
    subject: str
    kind: Optional[str]
    teacher: Optional[str]
    starts_at: datetime
    ends_at: datetime
    building_code: Optional[str]
    room: Optional[str]
    is_cancelled: bool

    def fingerprint(self) -> str:
        payload = "|".join(
            [
                self.etu_lesson_id,
                self.subject or "",
                self.kind or "",
                self.teacher or "",
                self.starts_at.isoformat(),
                self.ends_at.isoformat(),
                self.building_code or "",
                self.room or "",
                "C" if self.is_cancelled else "A",
            ]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:32]


@dataclass
class TrajectoryProfile:
    speciality: Optional[str]
    disciplines: List[str]
    competencies: List[str]


class ETUClient:
    def __init__(self, base_url: Optional[str] = None, trajectories_url: Optional[str] = None):
        s = get_settings()
        self.base_url = (base_url or s.etu_api_base).rstrip("/")
        self.trajectories_url = (trajectories_url or s.etu_trajectories_api_base).rstrip("/")

    async def fetch_group_schedule(self, group: str) -> List[RawLesson]:
        url = f"{self.base_url}/schedule"
        params = {"group": group}
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                r = await client.get(url, params=params)
                r.raise_for_status()
                payload = r.json()
        except Exception as exc:
            logger.warning("ETU schedule fetch failed for %s: %s", group, exc)
            return []
        return self._parse_schedule(payload)

    async def fetch_trajectory(self, etu_student_id: str) -> Optional[TrajectoryProfile]:
        url = f"{self.trajectories_url}/students/{etu_student_id}"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                r = await client.get(url)
                r.raise_for_status()
                payload = r.json()
        except Exception as exc:
            logger.warning("ETU trajectory fetch failed for %s: %s", etu_student_id, exc)
            return None
        return TrajectoryProfile(
            speciality=payload.get("speciality") or payload.get("program"),
            disciplines=[d.get("name", "") for d in payload.get("disciplines", []) if d.get("name")],
            competencies=[c.get("name", "") for c in payload.get("competencies", []) if c.get("name")],
        )

    @staticmethod
    def _parse_schedule(payload) -> List[RawLesson]:
        items = payload.get("lessons") if isinstance(payload, dict) else payload
        result: List[RawLesson] = []
        if not items:
            return result
        for item in items:
            try:
                starts_at = _parse_dt(item.get("starts_at") or item.get("start"))
                ends_at = _parse_dt(item.get("ends_at") or item.get("end"))
                if not starts_at or not ends_at:
                    continue
                building = (item.get("building") or {}) if isinstance(item.get("building"), dict) else {}
                building_code = item.get("building_code") or building.get("code")
                result.append(
                    RawLesson(
                        etu_lesson_id=str(item.get("id") or item.get("uuid") or _hash_id(item, starts_at)),
                        subject=item.get("subject") or item.get("title") or "—",
                        kind=item.get("kind") or item.get("type"),
                        teacher=item.get("teacher") or item.get("lecturer"),
                        starts_at=starts_at,
                        ends_at=ends_at,
                        building_code=building_code,
                        room=item.get("room") or item.get("auditorium"),
                        is_cancelled=bool(item.get("is_cancelled") or item.get("cancelled")),
                    )
                )
            except Exception as exc:
                logger.debug("skip malformed lesson: %s", exc)
        return result


def _parse_dt(value) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value)
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except Exception:
        return None


def _hash_id(item, starts_at: datetime) -> str:
    base = f"{item.get('subject', '')}-{starts_at.isoformat()}"
    return hashlib.md5(base.encode("utf-8")).hexdigest()[:12]
