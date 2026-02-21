from fastapi import APIRouter, Depends, HTTPException

from app.config import get_settings
from app.schemas.weather import WeatherResponse
from app.services.openweather import OpenWeatherClient


router = APIRouter(prefix="/weather", tags=["weather"])
CITY_MAPPING = {"tokyo": "Tokyo", "osaka": "Osaka"}


def get_openweather_client() -> OpenWeatherClient:
    return OpenWeatherClient(settings=get_settings())


@router.get("/tokyo", response_model=WeatherResponse)
def get_tokyo_weather(client: OpenWeatherClient = Depends(get_openweather_client)) -> WeatherResponse:
    return client.fetch_tokyo_weather()


@router.get("/{city}", response_model=WeatherResponse)
def get_weather_by_city(
    city: str, client: OpenWeatherClient = Depends(get_openweather_client)
) -> WeatherResponse:
    mapped_city = CITY_MAPPING.get(city)
    if mapped_city is None:
        raise HTTPException(status_code=400, detail="city must be one of: tokyo, osaka")
    return client.fetch_weather(mapped_city)
