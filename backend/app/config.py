from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "etu-helper"
    database_url: str = "sqlite:///./etu.db"

    etu_api_base: str = "https://digital.etu.ru/api"
    etu_trajectories_api_base: str = "https://digital.etu.ru/trajectories/api"

    yandex_geocoder_api_key: str = ""
    yandex_router_api_key: str = ""
    yandex_geocoder_url: str = "https://geocode-maps.yandex.ru/1.x"
    yandex_router_url: str = "https://api.routing.yandex.net/v2/route"

    researchinspb_api_base: str = "https://researchinspb.ru/api/v1/public"
    kudago_api_base: str = "https://kudago.com/public-api/v1.4"
    timepad_api_base: str = "https://api.timepad.ru/v1"
    timepad_api_token: str = ""
    twogis_api_key: str = "demo"

    jwt_secret: str = "change-me-please"
    jwt_algorithm: str = "HS256"
    jwt_ttl_minutes: int = 43200

    leave_home_buffer_minutes: int = 10
    deadline_remind_days: str = "3,1"
    schedule_refresh_interval_min: int = 15

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    @property
    def deadline_remind_days_list(self) -> List[int]:
        return [int(x) for x in self.deadline_remind_days.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
