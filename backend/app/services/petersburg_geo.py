from __future__ import annotations

import logging
import re
from typing import Optional

import httpx

from app.services.yandex import GeoPoint

logger = logging.getLogger(__name__)

BASE_URL = "https://geocode.gate.petersburg.ru"


def _strip_city(address: str) -> str:
    """Убирает 'Санкт-Петербург' из начала адреса — API его не ожидает."""
    cleaned = re.sub(
        r"^(санкт-петербург|спб|saint-petersburg)[,\s]+",
        "",
        address.strip(),
        flags=re.IGNORECASE,
    )
                                      
    cleaned = re.sub(r"^\d{6}[,\s]+", "", cleaned)
    return cleaned.strip()


async def geocode(address: str) -> Optional[GeoPoint]:
    """
    Геокодирует адрес через geocode.gate.petersburg.ru.
    Возвращает GeoPoint или None если адрес не найден.
    Работает без API-ключа.
    """
    if not address:
        return None

    street = _strip_city(address)
    if not street:
        return None

    try:
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            r = await client.get(
                f"{BASE_URL}/parse/free",
                params={"street": street},
            )
            r.raise_for_status()
            data = r.json()
    except Exception as exc:
        logger.warning("petersburg geocode failed for %r: %s", street, exc)
        return None

                                           
    if isinstance(data, list):
        if not data:
            return None
        item = data[0]
    elif isinstance(data, dict):
        item = data
    else:
        return None

    try:
        lat = float(item["Latitude"])
        lon = float(item["Longitude"])
        if lat == 0.0 and lon == 0.0:
            return None
        return GeoPoint(lat=lat, lon=lon)
    except (KeyError, TypeError, ValueError):
        logger.warning("petersburg geocode: unexpected response format: %s", data)
        return None


async def autocomplete(query: str) -> list[dict]:
    """Автодополнение адресов — для подсказок при вводе."""
    if not query:
        return []
    try:
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            r = await client.get(
                f"{BASE_URL}/autocomplete/universal",
                params={"s": _strip_city(query)},
            )
            r.raise_for_status()
            data = r.json()
            return data if isinstance(data, list) else []
    except Exception as exc:
        logger.warning("petersburg autocomplete failed: %s", exc)
        return []
