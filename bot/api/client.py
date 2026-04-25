import os
import httpx

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8001")

async def get_today_schedule(group: str) -> dict:
    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        r = await client.get("/api/v1/schedule/today", params={"groupNumber": group})
        r.raise_for_status()
        return r.json()

async def get_recommended_events(limit: int = 5) -> dict:
    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        r = await client.get("/api/v1/events/recommended", params={"limit": limit})
        r.raise_for_status()
        return r.json()

async def attend_event(event_id: int, status: str = "going") -> dict:
    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        r = await client.post(f"/api/v1/events/{event_id}/attend",
                              json={"status": status, "role": "participant", "comment": None})
        r.raise_for_status()
        return r.json()
