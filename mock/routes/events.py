from fastapi import APIRouter
from fastapi.responses import Response
from datetime import datetime, timezone, timedelta

router = APIRouter()

now = datetime.now(timezone.utc)

MOCK_EVENTS = [
    {
        "id": 301,
        "title": "Конференция «Молодёжь и наука» 2026",
        "type": "конференция",
        "format": "offline",
        "startsAt": (now + timedelta(days=17)).isoformat(),
        "endsAt": (now + timedelta(days=18)).isoformat(),
        "registration": {
            "startsAt": (now - timedelta(days=10)).isoformat(),
            "endsAt": (now + timedelta(days=3)).isoformat(),
            "isOpen": True,
            "daysLeft": 3
        },
        "organizer": "СПбГЭТУ ЛЭТИ",
        "location": {"address": "ул. Профессора Попова, 5", "coords": {"lat": 59.9726, "lon": 30.3172}},
        "score": 9.2,
        "matchReasons": ["Программная инженерия", "Разработка ПО"],
        "userStatus": "none"
    },
    {
        "id": 302,
        "title": "Хакатон по машинному обучению",
        "type": "конкурс",
        "format": "mixed",
        "startsAt": (now + timedelta(days=30)).isoformat(),
        "endsAt": (now + timedelta(days=31)).isoformat(),
        "registration": {
            "startsAt": (now - timedelta(days=5)).isoformat(),
            "endsAt": (now + timedelta(days=15)).isoformat(),
            "isOpen": True,
            "daysLeft": 15
        },
        "organizer": "Университет ИТМО",
        "location": {"address": "Кронверкский пр., 49", "coords": {"lat": 59.9567, "lon": 30.3087}},
        "score": 8.7,
        "matchReasons": ["ML", "Алгоритмы"],
        "userStatus": "going"
    },
    {
        "id": 303,
        "title": "Открытая лекция «Квантовые вычисления»",
        "type": "лекция",
        "format": "online",
        "startsAt": (now + timedelta(days=5)).isoformat(),
        "endsAt": (now + timedelta(days=5, hours=2)).isoformat(),
        "registration": {
            "startsAt": (now - timedelta(days=2)).isoformat(),
            "endsAt": (now + timedelta(days=4)).isoformat(),
            "isOpen": True,
            "daysLeft": 4
        },
        "organizer": "ЕПНиВШ",
        "location": None,
        "score": 7.1,
        "matchReasons": ["Физика", "Математика"],
        "userStatus": "none"
    },
    {
        "id": 304,
        "title": "Карьерный салон ЛЭТИ",
        "type": "карьерный салон",
        "format": "offline",
        "startsAt": (now + timedelta(days=10)).isoformat(),
        "endsAt": (now + timedelta(days=10, hours=4)).isoformat(),
        "registration": {
            "startsAt": (now - timedelta(days=1)).isoformat(),
            "endsAt": (now + timedelta(days=1)).isoformat(),
            "isOpen": True,
            "daysLeft": 1
        },
        "organizer": "Центр карьеры ЛЭТИ",
        "location": {"address": "ул. Профессора Попова, 5", "coords": {"lat": 59.9726, "lon": 30.3172}},
        "score": 8.0,
        "matchReasons": ["Студент"],
        "userStatus": "none"
    },
]

_user_statuses: dict[int, str] = {}


@router.get("/events/recommended")
def get_recommended(limit: int = 20):
    items = [
        {**e, "userStatus": _user_statuses.get(e["id"], e["userStatus"])}
        for e in MOCK_EVENTS[:limit]
    ]
    return {"items": items, "total": len(items)}


@router.get("/events/{event_id}")
def get_event(event_id: int):
    event = next((e for e in MOCK_EVENTS if e["id"] == event_id), None)
    if not event:
        return Response(status_code=404)
    return {**event, "userStatus": _user_statuses.get(event_id, event["userStatus"])}


@router.post("/events/{event_id}/attend")
def attend(event_id: int, body: dict):
    _user_statuses[event_id] = body.get("status", "going")
    return {"saved": True}


@router.get("/events/portfolio.pdf")
def get_portfolio():
    # Возвращаем минимальный PDF-байты (заглушка)
    stub_pdf = b"%PDF-1.4 mock portfolio"
    return Response(content=stub_pdf, media_type="application/pdf",
                    headers={"Content-Disposition": "attachment; filename=portfolio.pdf"})
