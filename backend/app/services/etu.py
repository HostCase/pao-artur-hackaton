from __future__ import annotations

import hashlib
import logging
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Tuple

import httpx

from app.config import get_settings

_publicated_cache: Dict[int, Tuple[float, list]] = {}
_CACHE_TTL = 300             

logger = logging.getLogger(__name__)

                                        
SLOT_START = {
    100: "08:00", 101: "09:50", 102: "11:40", 103: "13:40",
    104: "15:30", 105: "17:20", 106: "19:05", 107: "20:50",
                     
    208: "08:00", 209: "09:00", 210: "10:00", 211: "11:00",
    212: "12:00", 213: "13:00", 214: "14:00", 215: "15:00",
    216: "16:00", 217: "17:00", 218: "18:00", 219: "19:00",
    220: "20:00", 221: "21:00", 222: "22:00",
}

                                       
SLOT_END = {
    1100: "09:30", 1101: "11:20", 1102: "13:10", 1103: "15:10",
    1104: "17:00", 1105: "18:50", 1106: "20:35",
                                 
    1208: "09:00", 1209: "10:00", 1210: "11:00", 1211: "12:00",
    1212: "13:00", 1213: "14:00", 1214: "15:00", 1215: "16:00",
    1216: "17:00", 1217: "18:00", 1218: "19:00", 1219: "20:00",
    1220: "21:00", 1221: "22:00", 1222: "23:00",
}

WEEKDAY_MAP = {"MON": 0, "TUE": 1, "WED": 2, "THU": 3, "FRI": 4, "SAT": 5, "SUN": 6}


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
    is_distant: bool = False
    is_online: bool = False

    def fingerprint(self) -> str:
        payload = "|".join([
            self.etu_lesson_id,
            self.subject or "",
            self.kind or "",
            self.teacher or "",
            self.starts_at.isoformat(),
            self.ends_at.isoformat(),
            self.building_code or "",
            self.room or "",
            "C" if self.is_cancelled else "A",
        ])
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

    async def fetch_day_schedule(self, group_number: str, day: date) -> List[RawLesson]:
        """Запрашивает реальное расписание группы на конкретный день из ETU API."""
        current = await self._get_current()
        if not current:
            return []

        semester = current.get("semester", {})
        semester_id = semester.get("id")
        semester_start_str = semester.get("startDate", "")
        if not semester_id or not semester_start_str:
            return []

        try:
            semester_start = date.fromisoformat(semester_start_str[:10])
        except ValueError:
            return []

                                                                
        weeks_from_start = (day - semester_start).days // 7
        week_parity = "1" if weeks_from_start % 2 == 0 else "2"
        day_name = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"][day.weekday()]

        data = await self._fetch_publicated(semester_id)
        if not data:
            return []

        group = next((g for g in data if g.get("number") == group_number), None)
        if not group:
            logger.warning("Group %s not found in semester %s", group_number, semester_id)
            return []

        return self._parse_day(group, day, day_name, week_parity)

    async def fetch_group_schedule(self, group: str) -> List[RawLesson]:
        """Устаревший метод — сохранён для совместимости с refresh_group_schedule."""
        return []

    async def group_exists(self, group_number: str) -> Optional[bool]:
        """True/False если ETU API доступно; None если не удалось проверить."""
        current = await self._get_current()
        if not current:
            return None
        semester_id = (current.get("semester") or {}).get("id")
        if not semester_id:
            return None
        data = await self._fetch_publicated(semester_id)
        if data is None:
            return None
        return any(g.get("number") == group_number for g in data)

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

    async def _get_current(self) -> Optional[dict]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r = await client.get(f"{self.base_url}/general/current")
                r.raise_for_status()
                return r.json()
        except Exception as exc:
            logger.warning("ETU general/current failed: %s", exc)
            return None

    async def _fetch_publicated(self, semester_id: int) -> Optional[list]:
        cached = _publicated_cache.get(semester_id)
        if cached and time.monotonic() - cached[0] < _CACHE_TTL:
            return cached[1]
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                r = await client.get(
                    f"{self.base_url}/schedule/objects/publicated",
                    params={"scheduleId": semester_id},
                )
                r.raise_for_status()
                data = r.json()
        except Exception as exc:
            logger.warning("ETU schedule/objects/publicated failed: %s", exc)
            return cached[1] if cached else None
        _publicated_cache[semester_id] = (time.monotonic(), data)
        return data

    def _parse_day(
        self,
        group_data: dict,
        day: date,
        day_name: str,
        week_parity: str,
    ) -> List[RawLesson]:
        results: List[RawLesson] = []

        for obj in group_data.get("scheduleObjects", []):
            lesson = obj.get("lesson") or {}
            aud_res = lesson.get("auditoriumReservation") or {}
            res_time = aud_res.get("reservationTime") or {}

            if res_time.get("weekDay") != day_name:
                continue

                                                 
            lesson_week = res_time.get("week")
            if lesson_week is not None and lesson_week != week_parity:
                continue

            try:
                lesson_start_date = date.fromisoformat(res_time["startDate"][:10])
                lesson_end_date = date.fromisoformat(res_time["endDate"][:10])
            except (KeyError, ValueError, TypeError):
                continue
            if day < lesson_start_date or day > lesson_end_date:
                continue

            start_str = SLOT_START.get(res_time.get("startTime"))
            end_str = SLOT_END.get(res_time.get("endTime"))
            if not start_str or not end_str:
                continue

            starts_at = datetime.combine(day, datetime.strptime(start_str, "%H:%M").time())
            ends_at = datetime.combine(day, datetime.strptime(end_str, "%H:%M").time())

            aud_num = aud_res.get("auditoriumNumber") or ""
            building_code = aud_num[0] if aud_num and aud_num[0].isdigit() else None

            form = obj.get("form", "standard")
            is_distant = form == "distant"
            is_online = form == "online"

            subject = lesson.get("subject") or {}
            teacher = lesson.get("teacher") or {}

            results.append(RawLesson(
                etu_lesson_id=str(obj.get("id", "")),
                subject=subject.get("title") or "—",
                kind=subject.get("subjectType"),
                teacher=teacher.get("initials"),
                starts_at=starts_at,
                ends_at=ends_at,
                building_code=building_code,
                room=aud_num,
                is_cancelled=False,
                is_distant=is_distant,
                is_online=is_online,
            ))

        results.sort(key=lambda x: x.starts_at)
        return results
