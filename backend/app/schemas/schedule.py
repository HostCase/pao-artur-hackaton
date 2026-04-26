from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class LessonOut(BaseModel):
    id: Optional[int] = None
    subject: str
    kind: Optional[str]
    teacher: Optional[str]
    starts_at: datetime
    ends_at: datetime
    building_code: Optional[str]
    room: Optional[str]
    is_cancelled: bool

    class Config:
        from_attributes = True


class TransitionInfo(BaseModel):
    from_building: str
    to_building: str
    minutes: int
    distance_m: int


class DayBanner(BaseModel):
    leave_at: Optional[datetime] = None
    travel_minutes: Optional[int] = None
    text: str
    arrive_home_at: Optional[datetime] = None
    home_travel_minutes: Optional[int] = None
    home_text: Optional[str] = None


class DayScheduleOut(BaseModel):
    date: date
    lessons: List[LessonOut]
    transitions: List[TransitionInfo] = []
    banner: Optional[DayBanner] = None


class WeekScheduleOut(BaseModel):
    week_start: date
    days: List[DayScheduleOut]


class HomeRouteOut(BaseModel):
    travel_minutes: Optional[int] = None                                            
    distance_m: Optional[int] = None
    is_estimate: bool = False
    from_address: str
    maps_url: str


class ToUniRouteOut(BaseModel):
    travel_minutes: Optional[int] = None
    distance_m: Optional[int] = None
    is_estimate: bool = False
    to_address: str
    maps_url: str
    leave_at: Optional[datetime] = None
    first_lesson_at: Optional[datetime] = None


class PublicLessonOut(BaseModel):
    subject: str
    kind: Optional[str]
    teacher: Optional[str]
    starts_at: datetime
    ends_at: datetime
    room: Optional[str]
    building_code: Optional[str]
    building_lat: Optional[float]
    building_lon: Optional[float]
    is_distant: bool
    is_online: bool


class PublicDayScheduleOut(BaseModel):
    date: date
    lessons: List[PublicLessonOut]
