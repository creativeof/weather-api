from fastapi import APIRouter, Depends, HTTPException, Path

from app.config import get_settings
from app.schemas.weather import WeatherResponse
from app.services.openweather import CITY_NAME_MAPPING, OpenWeatherClient


router = APIRouter(prefix="/weather", tags=["weather"])


def get_openweather_client() -> OpenWeatherClient:
    return OpenWeatherClient(settings=get_settings())


@router.get("/tokyo", response_model=WeatherResponse)
def get_tokyo_weather(client: OpenWeatherClient = Depends(get_openweather_client)) -> WeatherResponse:
    return client.fetch_tokyo_weather()


@router.get("/{city}", response_model=WeatherResponse)
def get_weather_by_city(
    city: str = Path(..., description="City key (tokyo, osaka, sapporo, nagoya, fukuoka)"),
    client: OpenWeatherClient = Depends(get_openweather_client),
) -> WeatherResponse:
    mapped_city = CITY_NAME_MAPPING.get(city)
    if mapped_city is None:
        raise HTTPException(
            status_code=400,
            detail="city must be one of: tokyo, osaka, sapporo, nagoya, fukuoka",
        )
    return client.fetch_weather(mapped_city)
