from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class CoordsOut(BaseModel):
    lat: float
    lon: float


class BuildingRefOut(BaseModel):
    id: int
    name: str
    coords: CoordsOut


class WindowCandidateOut(BaseModel):
    type: str  # "library" | "wifi_spot" | "kudago_event"
    id: int
    title: str
    address: Optional[str] = None
    coords: CoordsOut
    travel_min_to: int
    travel_min_back: int
    useful_min: int
    open_until: Optional[str] = None
    starts_at: Optional[datetime] = None


class ScheduleWindowOut(BaseModel):
    starts_at: datetime
    ends_at: datetime
    duration_min: int
    from_building: Optional[BuildingRefOut] = None
    to_building: Optional[BuildingRefOut] = None
    candidates: List[WindowCandidateOut]


class WindowResponseOut(BaseModel):
    windows: List[ScheduleWindowOut]
