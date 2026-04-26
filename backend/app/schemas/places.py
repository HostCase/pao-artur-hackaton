from typing import List, Optional

from pydantic import BaseModel


class NearbyPlaceOut(BaseModel):
    id: str
    name: str
    address: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    distance_m: Optional[int] = None
    categories: List[str] = []


class NearbyPlacesOut(BaseModel):
    lat: float
    lon: float
    radius_km: float
    items: List[NearbyPlaceOut]
