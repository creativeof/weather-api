from datetime import datetime

from pydantic import BaseModel


class ForecastItem(BaseModel):
    timestamp: datetime
    temperature: float
    weather_description: str
    humidity: int


class ForecastResponse(BaseModel):
    city: str
    timezone: int
    items: list[ForecastItem]
