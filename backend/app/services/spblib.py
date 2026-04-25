from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import List, Optional

import httpx

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Regex for extracting closing time from Russian working-hours strings.
# Handles formats like:
#   "пн–пт 10:00–20:00, сб 11:00–18:00"
#   "ежедневно с 9.00 до 21.00"
#   "Режим работы: 10:00 - 22:00"
#   "пн, ср, пт 9-18; вт, чт 12-20"
# ---------------------------------------------------------------------------
_TIME_RE = re.compile(
    r"""
    (?:                                  # optional weekday/prefix
        (?:пн|вт|ср|чт|пт|сб|вс
          |пн[-–—]пт|пн[-–—]сб|пн[-–—]вс
          |понедельник|вторник|среда
          |четверг|пятница|суббота|воскресенье
          |ежедневно|ежедн\.?|ежед\.?|каждый\s+день|с
        )
        [,;:.\s]*
    )?
    (\d{1,2})(?:[:\.](\d{2}))?          # open HH[:MM]
    \s*[-–—до]+\s*
    (\d{1,2})(?:[:\.](\d{2}))?          # close HH[:MM]
    """,
    re.IGNORECASE | re.VERBOSE,
)


def parse_open_until(text: str) -> Optional[str]:
    """Возвращает время закрытия из строки с часами работы (первое найденное).

    >>> parse_open_until("пн–пт 10:00–20:00")
    '20:00'
    >>> parse_open_until("ежедневно с 9.00 до 21.00")
    '21:00'
    >>> parse_open_until("10-22")
    '22:00'
    >>> parse_open_until("")
    """
    if not text:
        return None
    matches = _TIME_RE.findall(text)
    if not matches:
        return None
    # Each match: (open_h, open_m, close_h, close_m) — m groups may be ""
    _, _, close_h, close_m = matches[0]
    cm = int(close_m) if close_m else 0
    return f"{int(close_h):02d}:{cm:02d}"


@dataclass
class LibraryInfo:
    id: int
    title: str
    address: str
    lat: float
    lon: float
    open_until: Optional[str] = None
    working_hours_raw: Optional[str] = None


# ---------------------------------------------------------------------------
# Fallback static list – major SPb libraries accessible from LETI area.
# Coordinates verified against OSM.
# ---------------------------------------------------------------------------
_FALLBACK: List[LibraryInfo] = [
    LibraryInfo(1,  "Библиотека Маяковского (ЦГПБ)",    "наб. р. Фонтанки, 46, СПб",        59.9279, 30.3402, "20:00"),
    LibraryInfo(2,  "Науч. библиотека ЛЭТИ",             "ул. Профессора Попова, 5, СПб",     59.9722, 30.3223, "20:00"),
    LibraryInfo(3,  "Библиотека «Петроградская»",         "Большой пр. П.С., 73, СПб",         59.9649, 30.3031, "20:00"),
    LibraryInfo(4,  "РНБ (Главное здание)",               "ул. Садовая, 18, СПб",              59.9296, 30.3365, "21:00"),
    LibraryInfo(5,  "Библиотека им. Л.Н. Толстого",      "2-я Советская ул., 6, СПб",         59.9328, 30.3680, "19:00"),
    LibraryInfo(6,  "Библиотека «Кировская»",             "Большой пр. В.О., 4, СПб",          59.9434, 30.2864, "19:00"),
    LibraryInfo(7,  "Библиотека им. А.С. Грина",         "ул. Чайковского, 24, СПб",          59.9461, 30.3603, "19:00"),
    LibraryInfo(8,  "Библиотека Технологического ин-та", "Загородный пр., 49, СПб",           59.9182, 30.3335, "20:00"),
]


async def fetch_libraries() -> List[LibraryInfo]:
    """Пытается спарсить spblib.ru; при любой ошибке возвращает _FALLBACK."""
    try:
        return await _scrape_spblib()
    except Exception as exc:
        logger.warning("spblib scrape failed (%s) — using static fallback", exc)
        return list(_FALLBACK)


async def _scrape_spblib() -> List[LibraryInfo]:
    try:
        from bs4 import BeautifulSoup
    except ImportError as e:
        raise RuntimeError("beautifulsoup4 not installed") from e

    candidates_urls = [
        "https://spblib.ru/about/branches",
        "https://spblib.ru/about/filials",
        "https://spblib.ru/about",
    ]

    html: Optional[str] = None
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        for url in candidates_urls:
            try:
                r = await client.get(url, headers={"Accept-Language": "ru,ru-RU;q=0.9"})
                r.raise_for_status()
                html = r.text
                break
            except Exception:
                continue

    if not html:
        raise RuntimeError("All spblib.ru URLs failed")

    soup = BeautifulSoup(html, "html.parser")
    results: List[LibraryInfo] = []

    # Try several generic card selectors — actual markup varies by site version
    selectors = [
        ".branch-card", ".library-item", "article.branch",
        ".filial", ".library-card", "[class*='branch']",
    ]
    cards = []
    for sel in selectors:
        cards = soup.select(sel)
        if cards:
            break

    for idx, card in enumerate(cards, start=1):
        title_el = card.select_one("h2, h3, .title, .name, [class*='title'], [class*='name']")
        addr_el  = card.select_one(".address, [class*='addr'], [itemprop='streetAddress']")
        hours_el = card.select_one(".hours, .schedule, [class*='work'], [class*='hour'], [class*='sched']")

        title    = title_el.get_text(" ", strip=True) if title_el else f"Библиотека {idx}"
        address  = addr_el.get_text(" ",  strip=True) if addr_el  else ""
        hrs_raw  = hours_el.get_text(" ", strip=True) if hours_el else None

        if not address:
            continue

        results.append(LibraryInfo(
            id=idx,
            title=title,
            address=address,
            lat=0.0,
            lon=0.0,
            open_until=parse_open_until(hrs_raw) if hrs_raw else None,
            working_hours_raw=hrs_raw,
        ))

    if not results:
        raise ValueError("No library cards found — selectors need update")

    return results
