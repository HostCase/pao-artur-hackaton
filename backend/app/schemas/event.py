from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


_IT_KEYWORDS = frozenset(
    ["it", "ai", "python", "java", "c++", "golang", "программир", "разработ",
     "хакатон", "hackathon", "технолог", "цифров", "data", "machine learning",
     "нейросет", "кибербезопасн", "devops", "backend", "frontend", "mobile"]
)


def _detect_it(source: Optional[str], direction: Optional[str], tags: Optional[str], title: str) -> bool:
    if source == "timepad":
        return True
    haystack = " ".join(filter(None, [title, direction or "", tags or ""])).lower()
    return any(kw in haystack for kw in _IT_KEYWORDS)


class EventOut(BaseModel):
    id: Optional[int] = None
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
    source: Optional[str] = None
    price: Optional[str] = None
    deadline_burning: bool = False
    is_it_event: bool = False
    user_status: Optional[str] = None
    user_role: Optional[str] = None

    class Config:
        from_attributes = True


class ParticipationIn(BaseModel):
    status: str = Field(default="going", pattern="^(going|attended|skipped|planning)$")
    role: Optional[str] = Field(default=None, pattern="^(participant|speaker|winner)$")
    note: Optional[str] = None


class ParticipationOut(BaseModel):
    id: int
    event_id: int
    status: str
    role: Optional[str]
    note: Optional[str]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class CareerFeed(BaseModel):
    items: List[EventOut]
    total: int
