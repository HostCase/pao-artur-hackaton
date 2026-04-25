from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import List, Optional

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
    """Возвращает список библиотек.

    spblib.ru рендерит карточки через JavaScript — статический скрапинг недоступен.
    Используем выверенный статический список библиотек рядом с ЛЭТИ.
    """
    return list(_FALLBACK)
