from fastapi import APIRouter, Query
from datetime import date

router = APIRouter()

# Координаты и адреса корпусов ЛЭТИ
_BUILDINGS = {
    1: {"id": 1, "name": "1 корпус", "address": "ул. Профессора Попова, 5, корп. 1", "coords": {"lat": 59.9725, "lon": 30.3165}},
    3: {"id": 3, "name": "3 корпус", "address": "ул. Профессора Попова, 5, корп. 3", "coords": {"lat": 59.9722, "lon": 30.3172}},
    5: {"id": 5, "name": "5 корпус", "address": "ул. Профессора Попова, 5, корп. 5", "coords": {"lat": 59.9720, "lon": 30.3178}},
    7: {"id": 7, "name": "7 корпус", "address": "ул. Льва Толстого, 2",             "coords": {"lat": 59.9719, "lon": 30.3185}},
}

# ─── Три тестовых сценария ────────────────────────────────────────────────────
# Выбирается через query-параметр ?scenario=normal|free|transit
# Дата проставляется динамически при каждом запросе.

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
        {"mode": "walking", "route": None, "from": "Дом",               "to": "Ост. Чкаловская",    "duration_min": 5},
        {"mode": "bus",     "route": "191", "from": "Ост. Чкаловская",  "to": "Ост. Петроградская", "duration_min": 18},
        {"mode": "walking", "route": None, "from": "Ост. Петроградская","to": "5 корпус",            "duration_min": 10},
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
        # 20 минут перерыв, но идти 15 — предупреждение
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


@router.get("/today")
def get_today(
    scenario: str = Query(default="normal", enum=["normal", "free", "transit"]),
):
    """
    Расписание на сегодня + время выхода для первой пары.

    Параметр ?scenario= позволяет переключать тестовый сценарий:
    - normal  — обычный день (3 пары, departure)
    - free    — выходной (пар нет)
    - transit — день с переходами между корпусами
    """
    base = _SCENARIOS[scenario]
    return {"date": str(date.today()), **base}


@router.get("/week")
def get_week(n: int = Query(default=12, ge=1, le=52)):
    """Расписание на неделю по номеру (без departure)."""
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
