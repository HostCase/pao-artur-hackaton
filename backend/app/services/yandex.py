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
    is_estimate: bool = False


# Local calibration for frequent ETU routes (fallback mode, no paid routing API).
# Values are one-way transit durations in minutes.
_TRANSIT_CALIBRATIONS: list[tuple["GeoPoint", "GeoPoint", int]] = [
    # LETI main <-> MSG (Новоизмайловский пр., 16)
    (GeoPoint(59.9722, 30.3223), GeoPoint(59.8684, 30.3076), 57),
    # LETI main <-> Кузнецовская, 9 (близкий кластер общежитий)
    (GeoPoint(59.9722, 30.3223), GeoPoint(59.8698, 30.3112), 55),
]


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
            # Request alternatives and pick the fastest one in code.
            "alternatives": "true",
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
            result = self._parse_best_route(data, mode)
        except (KeyError, TypeError, ValueError):
            result = self._fallback_route(origin, destination, mode)

        _route_cache[cache_key] = result
        return result

    @staticmethod
    def _fallback_route(o: GeoPoint, d: GeoPoint, mode: str) -> RouteInfo:
        beeline_m = _haversine_m(o.lat, o.lon, d.lat, d.lon)
        if mode == "transit":
            calibrated_min = _calibrated_transit_minutes(o, d)
            if calibrated_min is not None:
                # Keep distance plausible for UI, but lock duration to calibrated value.
                distance_m = int(beeline_m * 1.35)
                return RouteInfo(
                    duration_sec=calibrated_min * 60,
                    distance_m=distance_m,
                    is_estimate=True,
                )

            # For public transport, straight-line error is higher on short trips,
            # and lower on long trunk routes.
            if beeline_m < 3000:
                route_factor = 1.60
                speed_kmh = 14.5
                wait_min = 7
            elif beeline_m < 8000:
                route_factor = 1.45
                speed_kmh = 17.0
                wait_min = 6
            else:
                route_factor = 1.30
                speed_kmh = 20.0
                wait_min = 5
            distance_m = int(beeline_m * route_factor)
            duration_sec = int((distance_m / 1000) / speed_kmh * 3600) + wait_min * 60
            min_floor_sec = 6 * 60
        else:
            # Beeline underestimates real roads/walk paths.
            route_factor = {"walking": 1.25, "driving": 1.35}.get(mode, 1.5)
            distance_m = int(beeline_m * route_factor)
            speed_kmh = {"walking": 4.7, "driving": 22}.get(mode, 16)
            duration_sec = int((distance_m / 1000) / speed_kmh * 3600)
            min_floor_sec = 3 * 60

        duration_sec = max(duration_sec, min_floor_sec)
        return RouteInfo(duration_sec=duration_sec, distance_m=distance_m, is_estimate=True)

    @staticmethod
    def _parse_best_route(data: dict, mode: str) -> RouteInfo:
        """
        Pick the shortest route by duration.
        For transit mode, use only public-transport alternatives if API provides multiple routes.
        """
        routes_raw = data.get("routes")
        if not routes_raw and data.get("route"):
            routes_raw = [data["route"]]
        if not routes_raw:
            raise ValueError("No routes in response")

        all_candidates: list[tuple[int, int]] = []
        transit_candidates: list[tuple[int, int]] = []
        for route in routes_raw:
            duration = route.get("duration")
            distance = route.get("distance")
            if duration is None or distance is None:
                continue

            candidate = (int(duration), int(distance))
            all_candidates.append(candidate)
            if mode == "transit" and YandexClient._is_public_transport_route(route):
                transit_candidates.append(candidate)

        # For transit prefer explicit public-transport routes;
        # if response structure doesn't expose legs/steps, use all alternatives.
        candidates = transit_candidates if mode == "transit" and transit_candidates else all_candidates
        if not candidates:
            raise ValueError("No suitable routes in response")

        best_duration, best_distance = min(candidates, key=lambda x: x[0])
        return RouteInfo(
            duration_sec=best_duration,
            distance_m=best_distance,
            is_estimate=False,
        )

    @staticmethod
    def _is_public_transport_route(route: dict) -> bool:
        """
        Try to detect public transport segments in route payload.
        If structure is unknown, keep route to avoid false negatives.
        """
        legs = route.get("legs")
        if not isinstance(legs, list):
            return True

        has_transit = False
        for leg in legs:
            steps = leg.get("steps")
            if not isinstance(steps, list):
                continue
            for step in steps:
                transport = str(step.get("transport", "")).lower()
                step_type = str(step.get("type", "")).lower()
                if "transit" in transport or "masstransit" in transport:
                    has_transit = True
                if "transit" in step_type or "masstransit" in step_type:
                    has_transit = True
        return has_transit


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    from math import asin, cos, radians, sin, sqrt

    r = 6371000.0
    p1, p2 = radians(lat1), radians(lat2)
    dp = radians(lat2 - lat1)
    dl = radians(lon2 - lon1)
    a = sin(dp / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return 2 * r * asin(sqrt(a))


def _calibrated_transit_minutes(origin: GeoPoint, destination: GeoPoint) -> int | None:
    """
    Return calibrated transit duration for frequently used local routes.
    Accepts points within ~900m from calibration anchors to support nearby buildings.
    """
    radius_m = 900.0
    for a, b, minutes in _TRANSIT_CALIBRATIONS:
        direct_match = _haversine_m(origin.lat, origin.lon, a.lat, a.lon) <= radius_m and _haversine_m(
            destination.lat, destination.lon, b.lat, b.lon
        ) <= radius_m
        reverse_match = _haversine_m(origin.lat, origin.lon, b.lat, b.lon) <= radius_m and _haversine_m(
            destination.lat, destination.lon, a.lat, a.lon
        ) <= radius_m
        if direct_match or reverse_match:
            return minutes
    return None
