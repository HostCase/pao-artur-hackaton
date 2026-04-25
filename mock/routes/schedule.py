import json
import httpx
from pathlib import Path
from fastapi import APIRouter, Query, HTTPException
from datetime import date

router = APIRouter()

ETU_API = "https://digital.etu.ru/api"

_FIXTURE_PATH = Path(__file__).parent.parent / "fixtures" / "schedule.json"
_FIXTURE: dict = json.loads(_FIXTURE_PATH.read_text(encoding="utf-8")) if _FIXTURE_PATH.exists() else {}

# Время пар ЛЭТИ (номер пары → (начало, конец))
_PAIR_TIMES = {
    1: ("8:00", "9:30"),
    2: ("9:50", "11:20"),
    3: ("11:40", "13:10"),
    4: ("13:30", "15:00"),
    5: ("15:20", "16:50"),
    6: ("17:10", "18:40"),
    7: ("18:50", "20:20"),
}

_WEEKDAY_MAP = {0: "MON", 1: "TUE", 2: "WED", 3: "THU", 4: "FRI", 5: "SAT", 6: "SUN"}

_BUILDINGS = {
    1: {"id": 1, "name": "1 корпус", "address": "ул. Профессора Попова, 5, корп. 1", "coords": {"lat": 59.9725, "lon": 30.3165}},
    2: {"id": 2, "name": "2 корпус", "address": "ул. Профессора Попова, 5, корп. 2", "coords": {"lat": 59.9723, "lon": 30.3168}},
    3: {"id": 3, "name": "3 корпус", "address": "ул. Профессора Попова, 5, корп. 3", "coords": {"lat": 59.9722, "lon": 30.3172}},
    4: {"id": 4, "name": "4 корпус", "address": "ул. Профессора Попова, 5, корп. 4", "coords": {"lat": 59.9721, "lon": 30.3175}},
    5: {"id": 5, "name": "5 корпус", "address": "ул. Профессора Попова, 5, корп. 5", "coords": {"lat": 59.9720, "lon": 30.3178}},
    7: {"id": 7, "name": "7 корпус", "address": "ул. Льва Толстого, 2",             "coords": {"lat": 59.9719, "lon": 30.3185}},
}

# ─── Тестовые сценарии (fallback при отсутствии groupNumber) ─────────────────

_LESSONS_NORMAL = [
    {
        "id": 1001,
        "time_start": "09:00",
        "time_end": "10:30",
        "subject": "Математический анализ",
        "type": "лекция",
        "teacher": "Иванов И.И.",
        "room": "5212",
        "building": _BUILDINGS[5],
        "transition_from_prev": None,
    },
    {
        "id": 1002,
        "time_start": "10:50",
        "time_end": "12:20",
        "subject": "Физика",
        "type": "практика",
        "teacher": "Петров П.П.",
        "room": "3104",
        "building": _BUILDINGS[3],
        "transition_from_prev": {"duration_min": 8, "mode": "walking", "warning": None},
    },
    {
        "id": 1003,
        "time_start": "14:00",
        "time_end": "15:30",
        "subject": "Программирование",
        "type": "лаб",
        "teacher": "Сидоров С.С.",
        "room": "1301",
        "building": _BUILDINGS[1],
        "transition_from_prev": None,
    },
]

_DEPARTURE_NORMAL = {
    "leave_at": "08:12",
    "arrive_by": "08:50",
    "duration_min": 38,
    "legs": [
        {"mode": "walking", "route": None,   "from": "Дом",               "to": "Ост. Чкаловская",    "duration_min": 5},
        {"mode": "bus",     "route": "191",  "from": "Ост. Чкаловская",   "to": "Ост. Петроградская", "duration_min": 18},
        {"mode": "walking", "route": None,   "from": "Ост. Петроградская","to": "5 корпус",            "duration_min": 10},
    ],
}

_LESSONS_TRANSIT = [
    {
        "id": 2001,
        "time_start": "09:00",
        "time_end": "10:30",
        "subject": "Теория автоматов",
        "type": "лекция",
        "teacher": "Кузнецов К.К.",
        "room": "5310",
        "building": _BUILDINGS[5],
        "transition_from_prev": None,
    },
    {
        "id": 2002,
        "time_start": "10:50",
        "time_end": "12:20",
        "subject": "Базы данных",
        "type": "лаб",
        "teacher": "Морозов М.М.",
        "room": "7205",
        "building": _BUILDINGS[7],
        "transition_from_prev": {"duration_min": 15, "mode": "walking", "warning": "мало времени!"},
    },
    {
        "id": 2003,
        "time_start": "14:00",
        "time_end": "15:30",
        "subject": "Операционные системы",
        "type": "практика",
        "teacher": "Лебедев Л.Л.",
        "room": "3201",
        "building": _BUILDINGS[3],
        "transition_from_prev": {"duration_min": 12, "mode": "walking", "warning": None},
    },
]

_SCENARIOS: dict[str, dict] = {
    "normal": {
        "lessons": _LESSONS_NORMAL,
        "departure": _DEPARTURE_NORMAL,
    },
    "free": {
        "lessons": [],
        "departure": None,
    },
    "transit": {
        "lessons": _LESSONS_TRANSIT,
        "departure": {
            "leave_at": "08:20",
            "arrive_by": "08:50",
            "duration_min": 30,
            "legs": [
                {"mode": "walking", "route": None,  "from": "Дом",             "to": "Ост. Чкаловская", "duration_min": 5},
                {"mode": "bus",     "route": "46",  "from": "Ост. Чкаловская", "to": "ЛЭТИ",            "duration_min": 20},
                {"mode": "walking", "route": None,  "from": "ЛЭТИ",            "to": "5 корпус",        "duration_min": 5},
            ],
        },
    },
}


# ─── ETU API helpers ──────────────────────────────────────────────────────────

def _semester_start(semester_seasons: list) -> date:
    for s in semester_seasons:
        gss = s.get("GroupSemesterSeason") or {}
        raw = gss.get("semesterStart") or s.get("startDate")
        if raw:
            return date.fromisoformat(raw[:10])
    today = date.today()
    year = today.year if today.month >= 9 else today.year - 1
    return date(year, 9, 1)


def _week_parity(today: date, sem_start: date) -> str:
    """Return "1" (odd weeks) or "2" (even weeks) relative to semester start."""
    return "1" if ((today - sem_start).days // 7) % 2 == 0 else "2"


def _decode_pair(start_code: int, end_code: int) -> tuple[str, str]:
    start = _PAIR_TIMES.get(start_code % 100, ("?", "?"))[0]
    end   = _PAIR_TIMES.get(end_code   % 100, ("?", "?"))[1]
    return start, end


def _building_from_room(room: str) -> dict | None:
    if not room:
        return None
    try:
        return _BUILDINGS.get(int(room[0]))
    except (ValueError, IndexError):
        return None


def _today_from_etu(group_number: str, target_date: date | None = None) -> dict:
    today = target_date or date.today()
    weekday = _WEEKDAY_MAP[today.weekday()]

    try:
        with httpx.Client(timeout=10) as client:
            r = client.get(
                f"{ETU_API}/schedule/objects/publicated",
                params={"groupNumber": group_number},
            )
            r.raise_for_status()
            data = r.json()
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"ETU API error: {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"ETU API unreachable: {e}")

    if not data:
        raise HTTPException(status_code=404, detail=f"Group {group_number!r} not found in ETU API")

    group = data[0]
    sem_start = _semester_start(group.get("semesterSeasons", []))
    parity = _week_parity(today, sem_start)

    raw_objects = group.get("scheduleObjects", [])
    lessons = []

    for so in raw_objects:
        lesson = so.get("lesson", {})

        # Prefer substitution auditorium/teacher if set
        ar = lesson.get("newAuditoriumReservation") or lesson.get("auditoriumReservation")
        if not ar:
            continue

        rt = ar.get("reservationTime") or {}

        if rt.get("weekDay") != weekday:
            continue

        lesson_week = rt.get("week")
        if lesson_week and lesson_week != parity:
            continue

        # Date range check
        sd = rt.get("startDate")
        ed = rt.get("endDate")
        if sd and date.fromisoformat(sd[:10]) > today:
            continue
        if ed and date.fromisoformat(ed[:10]) < today:
            continue

        start_code = rt.get("startTime", 0)
        end_code   = rt.get("endTime",   0)
        time_start, time_end = _decode_pair(start_code, end_code)
        pair_num = start_code % 100

        subject = lesson.get("subject") or {}
        teacher = (lesson.get("newTeacher") or lesson.get("teacher")) or {}
        room    = ar.get("auditoriumNumber") or (ar.get("auditorium") or {}).get("displayName") or ""

        lessons.append({
            "_pair": pair_num,
            "id":           so.get("id"),
            "time_start":   time_start,
            "time_end":     time_end,
            "subject":      subject.get("title", ""),
            "type":         subject.get("subjectType"),
            "teacher":      teacher.get("initials"),
            "room":         room or None,
            "building":     _building_from_room(room),
            "is_remote":    not bool(room),
            "transition_from_prev": None,
        })

    lessons.sort(key=lambda x: x["_pair"])
    for l in lessons:
        del l["_pair"]

    return {"date": str(today), "lessons": lessons, "departure": None}


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.get("/today")
def get_today(
    group_number: str | None = Query(default=None, alias="groupNumber"),
    date_param: str | None = Query(default=None, alias="date"),
    scenario: str = Query(default="normal", enum=["normal", "free", "transit"]),
):
    if group_number:
        target = date.fromisoformat(date_param) if date_param else date.today()
        date_key = str(target)
        if group_number in _FIXTURE and date_key in _FIXTURE[group_number]:
            return _FIXTURE[group_number][date_key]
        return _today_from_etu(group_number, target)
    base = _SCENARIOS[scenario]
    return {"date": str(date.today()), **base}


@router.get("/week")
def get_week(n: int = Query(default=12, ge=1, le=52)):
    return {
        "week_num": n,
        "days": {
            "monday":    _LESSONS_NORMAL,
            "tuesday":   [],
            "wednesday": _LESSONS_TRANSIT,
            "thursday":  _LESSONS_NORMAL[:2],
            "friday":    [],
            "saturday":  [],
        },
    }


@router.post("/subscribe")
def subscribe(body: dict):
    return {"subscribed": True}
