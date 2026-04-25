from fastapi import APIRouter
from datetime import date

router = APIRouter()

# ─── Заготовленные сценарии ───────────────────────────────────────────────────
# Меняй SCENARIO чтобы тестировать разные кейсы:
# "normal"  — обычный день с 3 парами и departure
# "free"    — выходной, пар нет
# "transit" — есть переход между корпусами

SCENARIO = "normal"

SCENARIOS = {
    "normal": {
        "date": str(date.today()),
        "lessons": [
            {
                "id": 1001,
                "timeStart": "09:00",
                "timeEnd": "10:30",
                "subject": "Математический анализ",
                "type": "лекция",
                "teacher": "Иванов И.И.",
                "room": "5212",
                "building": {"id": 5, "name": "5 корпус", "address": "ул. Профессора Попова, 5", "coords": {"lat": 59.9720, "lon": 30.3178}},
                "transitionFromPrev": None
            },
            {
                "id": 1002,
                "timeStart": "10:50",
                "timeEnd": "12:20",
                "subject": "Физика",
                "type": "практика",
                "teacher": "Петров П.П.",
                "room": "3104",
                "building": {"id": 3, "name": "3 корпус", "address": "ул. Профессора Попова, 5", "coords": {"lat": 59.9722, "lon": 30.3172}},
                "transitionFromPrev": {"durationMin": 8, "mode": "walking", "warning": None}
            },
            {
                "id": 1003,
                "timeStart": "14:00",
                "timeEnd": "15:30",
                "subject": "Программирование",
                "type": "лаб",
                "teacher": "Сидоров С.С.",
                "room": "1301",
                "building": {"id": 1, "name": "1 корпус", "address": "ул. Профессора Попова, 5", "coords": {"lat": 59.9725, "lon": 30.3165}},
                "transitionFromPrev": None
            }
        ],
        "departure": {
            "leaveAt": "08:12",
            "arriveBy": "08:50",
            "durationMin": 38,
            "legs": [
                {"mode": "walking", "route": None, "from": "Дом", "to": "Ост. Чкаловская", "durationMin": 5},
                {"mode": "bus", "route": "191", "from": "Ост. Чкаловская", "to": "Ост. Петроградская", "durationMin": 18},
                {"mode": "walking", "route": None, "from": "Ост. Петроградская", "to": "5 корпус", "durationMin": 10}
            ]
        }
    },
    "free": {
        "date": str(date.today()),
        "lessons": [],
        "departure": None
    },
    "transit": {
        "date": str(date.today()),
        "lessons": [
            {
                "id": 2001,
                "timeStart": "09:00", "timeEnd": "10:30",
                "subject": "Теория автоматов", "type": "лекция",
                "teacher": "Кузнецов К.К.", "room": "5310",
                "building": {"id": 5, "name": "5 корпус", "address": "...", "coords": {"lat": 59.9720, "lon": 30.3178}},
                "transitionFromPrev": None
            },
            {
                "id": 2002,
                "timeStart": "10:50", "timeEnd": "12:20",
                "subject": "Базы данных", "type": "лаб",
                "teacher": "Морозов М.М.", "room": "7205",
                "building": {"id": 7, "name": "7 корпус", "address": "...", "coords": {"lat": 59.9719, "lon": 30.3185}},
                "transitionFromPrev": {"durationMin": 15, "mode": "walking", "warning": "мало времени!"}
            }
        ],
        "departure": {"leaveAt": "08:20", "arriveBy": "08:50", "durationMin": 30, "legs": []}
    }
}


@router.get("/today")
def get_today():
    return SCENARIOS[SCENARIO]


@router.get("/week")
def get_week(n: int = 12):
    return {
        "weekNum": n,
        "days": {
            "monday":    SCENARIOS["normal"]["lessons"],
            "tuesday":   [],
            "wednesday": SCENARIOS["transit"]["lessons"],
            "thursday":  SCENARIOS["normal"]["lessons"][:2],
            "friday":    [],
            "saturday":  []
        }
    }


@router.post("/subscribe")
def subscribe(body: dict):
    return {"subscribed": True}
