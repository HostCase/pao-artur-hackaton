"""
Mock-сервер «Студент СПб»
Запускается командой: uvicorn mock.main:app --port 8001 --reload

Имитирует все эндпоинты backend с заготовленными данными.
Frontend и Android используют его пока backend в разработке.
Переключение: поменять VITE_API_BASE_URL / BACKEND_URL в .env
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import schedule, events, programs

app = FastAPI(title="Student SPb Mock Server", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(schedule.router, prefix="/api/v1/schedule", tags=["schedule"])
app.include_router(events.router,   prefix="/api/v1",          tags=["events"])
app.include_router(programs.router, prefix="/api/v1/programs", tags=["programs"])


@app.get("/health")
def health():
    return {"status": "ok", "service": "mock"}
