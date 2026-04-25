from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

# In-memory route cache: (lat1, lon1, lat2, lon2, mode) → RouteInfo
# Координаты округляются до 4 знаков (~11 м) — достаточно для маршрутов по городу.
_route_cache: Dict[Tuple, "RouteInfo"] = {}

_PLACEHOLDER_KEYS = {"", "replace-me", "your-key-here"}


@dataclass
class GeoPoint:
    lat: float
    lon: float


@dataclass
class RouteInfo:
    duration_sec: int
    distance_m: int


class YandexClient:
    def __init__(self):
        s = get_settings()
        self.geocoder_url = s.yandex_geocoder_url
        self.router_url = s.yandex_router_url
        self.geocoder_key = s.yandex_geocoder_api_key
        self.router_key = s.yandex_router_api_key

    def _router_key_valid(self) -> bool:
        return self.router_key not in _PLACEHOLDER_KEYS

    def _geocoder_key_valid(self) -> bool:
        return bool(self.geocoder_key) and self.geocoder_key not in _PLACEHOLDER_KEYS

    async def geocode(self, address: str) -> Optional[GeoPoint]:
        if not address or not self._geocoder_key_valid():
            return None
        params = {
            "apikey": self.geocoder_key,
            "geocode": address,
            "format": "json",
            "results": 1,
            "lang": "ru_RU",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r = await client.get(self.geocoder_url, params=params)
                r.raise_for_status()
                data = r.json()
        except Exception as exc:
            logger.warning("yandex geocode failed: %s", exc)
            return None

        try:
            features = data["response"]["GeoObjectCollection"]["featureMember"]
            if not features:
                return None
            pos = features[0]["GeoObject"]["Point"]["pos"]
            lon_str, lat_str = pos.split(" ")
            return GeoPoint(lat=float(lat_str), lon=float(lon_str))
        except (KeyError, ValueError, IndexError):
            return None

    async def route(
        self,
        origin: GeoPoint,
        destination: GeoPoint,
        mode: str = "driving",
    ) -> Optional[RouteInfo]:
        if not origin or not destination:
            return None

        cache_key = (
            round(origin.lat, 4), round(origin.lon, 4),
            round(destination.lat, 4), round(destination.lon, 4),
            mode,
        )
        if cache_key in _route_cache:
            return _route_cache[cache_key]

        # Если ключ не задан — сразу Haversine, без HTTP
        if not self._router_key_valid():
            result = self._fallback_route(origin, destination, mode)
            _route_cache[cache_key] = result
            return result

        params = {
            "apikey": self.router_key,
            "waypoints": f"{origin.lat},{origin.lon}|{destination.lat},{destination.lon}",
            "mode": mode,
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r = await client.get(self.router_url, params=params)
                r.raise_for_status()
                data = r.json()
        except Exception as exc:
            logger.warning("yandex route failed: %s, falling back to haversine estimate", exc)
            result = self._fallback_route(origin, destination, mode)
            _route_cache[cache_key] = result
            return result

        try:
            route = data["route"]
            result = RouteInfo(
                duration_sec=int(route["duration"]),
                distance_m=int(route["distance"]),
            )
        except (KeyError, TypeError):
            result = self._fallback_route(origin, destination, mode)

        _route_cache[cache_key] = result
        return result

    @staticmethod
    def _fallback_route(o: GeoPoint, d: GeoPoint, mode: str) -> RouteInfo:
        distance_m = int(_haversine_m(o.lat, o.lon, d.lat, d.lon))
        # Average urban speeds: walking ~5 km/h, transit ~20 km/h, driving ~25 km/h.
        speed_kmh = {"walking": 5, "transit": 20, "driving": 25}.get(mode, 20)
        duration_sec = int((distance_m / 1000) / speed_kmh * 3600)
        return RouteInfo(duration_sec=duration_sec, distance_m=distance_m)


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    from math import asin, cos, radians, sin, sqrt

    r = 6371000.0
    p1, p2 = radians(lat1), radians(lat2)
    dp = radians(lat2 - lat1)
    dl = radians(lon2 - lon1)
    a = sin(dp / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return 2 * r * asin(sqrt(a))
