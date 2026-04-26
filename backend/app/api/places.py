from math import asin, cos, radians, sin, sqrt
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.api.deps import get_current_user
from app.models import User
from app.services.twogis import TwoGisClient

router = APIRouter(prefix="/api/places", tags=["places"])


class PlaceOut(BaseModel):
    external_id: str
    title: str
    address: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    distance_m: Optional[int]
    schedule: Optional[str]
    phone: Optional[str]
    rubrics: Optional[str]


@router.get("/nearby", response_model=List[PlaceOut])
async def nearby_places(
    lat: float = Query(..., description="Широта"),
    lon: float = Query(..., description="Долгота"),
    radius_km: float = Query(1.5, ge=0.1, le=10.0, description="Радиус поиска в километрах"),
    current: User = Depends(get_current_user),
):
    """Кафе, антикафе и коворкинги рядом с точкой (через 2GIS)."""
    radius_m = int(radius_km * 1000)
    raw = await TwoGisClient().fetch_places(lat=lat, lon=lon, radius_m=radius_m)
    items = [
        PlaceOut(
            external_id=p.external_id,
            title=p.title,
            address=p.address,
            lat=p.lat,
            lon=p.lon,
            distance_m=_distance_m(lat, lon, p.lat, p.lon) if p.lat is not None and p.lon is not None else None,
            schedule=p.schedule,
            phone=p.phone,
            rubrics=p.rubrics,
        )
        for p in raw
    ]
    items.sort(key=lambda x: x.distance_m if x.distance_m is not None else 10**9)
    return items


def _distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    r = 6371000.0
    p1, p2 = radians(lat1), radians(lat2)
    dp = radians(lat2 - lat1)
    dl = radians(lon2 - lon1)
    a = sin(dp / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return int(2 * r * asin(sqrt(a)))
