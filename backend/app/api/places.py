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
    return [
        PlaceOut(
            external_id=p.external_id,
            title=p.title,
            address=p.address,
            lat=p.lat,
            lon=p.lon,
            schedule=p.schedule,
            phone=p.phone,
            rubrics=p.rubrics,
        )
        for p in raw
    ]
