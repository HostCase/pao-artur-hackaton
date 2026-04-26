from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger(__name__)

                                                                                
                                                                                  
_API_URL = "https://api.petersburg.ru/rest/2212/"


@dataclass
class WifiSpot:
    id: int
    title: str
    address: str
    lat: float
    lon: float


                                                                             
                                                                      
                       
                                                                             
_FALLBACK: List[WifiSpot] = [
    WifiSpot(1,  "Surf Coffee (Петроградская)",    "Большой пр. П.С., 29, СПб",   59.9605, 30.3029),
    WifiSpot(2,  "Cofix (Кронверкская)",           "Кронверкская ул., 1, СПб",    59.9553, 30.3159),
    WifiSpot(3,  "Буше (Петроградский р-н)",       "Малый пр. П.С., 61, СПб",     59.9586, 30.3040),
    WifiSpot(4,  "Starbucks (Горьковская)",        "Кронверкский пр., 23, СПб",   59.9545, 30.3183),
    WifiSpot(5,  "Co-working «Зона 51»",           "ул. Льва Толстого, 9, СПб",   59.9659, 30.3158),
    WifiSpot(6,  "Кофемания (В.О.)",              "Большой пр. В.О., 55, СПб",   59.9437, 30.2780),
    WifiSpot(7,  "Читалка ЛЭТИ (3 корпус)",       "ул. Профессора Попова, 5, СПб", 59.9716, 30.3245),
]


async def fetch_wifi_spots() -> List[WifiSpot]:
    """Загружает точки Wi-Fi из api.petersburg.ru (dataset 2212).
    При ошибке мягко возвращает статический список."""
    try:
        return await _fetch_from_api()
    except Exception as exc:
        logger.warning("wifi_spots fetch failed (%s) — using static fallback", exc)
        return list(_FALLBACK)


async def _fetch_from_api() -> List[WifiSpot]:
                                                                               
                                                                             
    async with httpx.AsyncClient(timeout=15.0, verify=False) as client:
        r = await client.get(_API_URL, params={"limit": 300, "offset": 0})
        r.raise_for_status()
        data = r.json()

    records: List[Dict[str, Any]] = _extract_records(data)
    if not records:
        raise ValueError("Empty response from api.petersburg.ru")

    results: List[WifiSpot] = []
    for idx, rec in enumerate(records[:300], start=1):
        title   = _pick(rec, "name", "Name", "organization", "title", "address") or f"Wi-Fi {idx}"
        address = _pick(rec, "address", "Address", "location", "place") or ""

        try:
            lat = float(_pick(rec, "lat", "Lat", "latitude",  "x") or 0)
            lon = float(_pick(rec, "lon", "Lon", "longitude", "y") or 0)
        except (TypeError, ValueError):
            lat, lon = 0.0, 0.0

        if lat == 0.0 and lon == 0.0:
                                    
            coords = rec.get("coords") or rec.get("coordinates") or {}
            if isinstance(coords, dict):
                try:
                    lat = float(coords.get("lat") or coords.get("latitude") or 0)
                    lon = float(coords.get("lon") or coords.get("longitude") or 0)
                except (TypeError, ValueError):
                    pass

        if lat == 0.0 and lon == 0.0:
            continue

        results.append(WifiSpot(id=idx, title=str(title), address=str(address), lat=lat, lon=lon))

    if not results:
        raise ValueError("No usable wifi records (no coordinates)")

    return results


def _extract_records(data: Any) -> List[Dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("records", "result", "data", "items", "features"):
            sub = data.get(key)
            if isinstance(sub, list):
                return sub
            if isinstance(sub, dict):
                inner = sub.get("records") or sub.get("rows") or []
                if isinstance(inner, list):
                    return inner
    return []


def _pick(rec: Dict[str, Any], *keys: str) -> Optional[str]:
    for k in keys:
        v = rec.get(k)
        if v is not None and str(v).strip():
            return str(v).strip()
    return None
