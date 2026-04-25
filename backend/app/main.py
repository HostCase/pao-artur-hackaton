from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, career, places, portfolio, schedule, window
from app.config import get_settings
from app.database import init_db
from app.tasks.scheduler import build_scheduler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _seed_buildings()
    scheduler = build_scheduler()
    scheduler.start()
    app.state.scheduler = scheduler
    try:
        yield
    finally:
        scheduler.shutdown(wait=False)


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(schedule.router)
app.include_router(career.router)
app.include_router(portfolio.router)
app.include_router(places.router)
app.include_router(window.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


def _seed_buildings() -> None:
    from sqlalchemy import select

    from app.database import SessionLocal
    from app.models import Building

    seed = [
        ("1", "Главный корпус ЛЭТИ", "ул. Профессора Попова, 5, Санкт-Петербург", 59.9722, 30.3223),
        ("2", "Корпус 2", "ул. Профессора Попова, 5к2, Санкт-Петербург", 59.9719, 30.3236),
        ("3", "Корпус 3", "ул. Профессора Попова, 5к3, Санкт-Петербург", 59.9716, 30.3245),
        ("4", "Корпус 4", "ул. Профессора Попова, 5к4, Санкт-Петербург", 59.9712, 30.3254),
        ("5", "Корпус 5", "ул. Профессора Попова, 5к5, Санкт-Петербург", 59.9709, 30.3260),
    ]

    db = SessionLocal()
    try:
        existing = {b.code for b in db.scalars(select(Building))}
        for code, name, address, lat, lon in seed:
            if code in existing:
                continue
            db.add(Building(code=code, name=name, address=address, lat=lat, lon=lon))
        db.commit()
    finally:
        db.close()
