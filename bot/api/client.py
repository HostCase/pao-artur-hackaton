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
        r = await client.post(
            f"/api/v1/events/{event_id}/attend",
            json={"status": status, "role": "participant", "comment": None},
        )
        r.raise_for_status()
        return r.json()


async def subscribe_notifications(
    telegram_id: int,
    notify_departure: bool = True,
    notify_changes: bool = True,
    departure_buffer_min: int = 10,
) -> dict:
    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        channels = ["telegram"] if (notify_departure or notify_changes) else []
        r = await client.post(
            "/api/v1/schedule/subscribe",
            json={
                "channels": channels,
                "fcm_token": None,
                "notify_departure": notify_departure,
                "notify_changes": notify_changes,
                "departure_buffer_min": departure_buffer_min,
            },
        )
        r.raise_for_status()
        return r.json()
