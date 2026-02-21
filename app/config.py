import os

from dotenv import load_dotenv
from pydantic import BaseModel


load_dotenv()


class Settings(BaseModel):
    openweathermap_api_key: str
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5/weather"
    openweather_forecast_base_url: str = "https://api.openweathermap.org/data/2.5/forecast"
    timeout_seconds: float = 10.0


def get_settings() -> Settings:
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHERMAP_API_KEY is required")

    return Settings(openweathermap_api_key=api_key)
