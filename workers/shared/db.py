"""Общий модуль для подключения к БД и HTTP-запросов к backend."""
import os
import httpx

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8080")

def post_internal(path: str, payload: dict) -> dict:
    """Отправить данные во внутренний эндпоинт backend."""
    with httpx.Client(base_url=BACKEND_URL, timeout=30) as client:
        r = client.post(f"/internal{path}", json=payload)
        r.raise_for_status()
        return r.json()
