from pydantic import BaseModel


class WeatherResponse(BaseModel):
    city: str
    temperature: float
    weather_description: str
    humidity: int
