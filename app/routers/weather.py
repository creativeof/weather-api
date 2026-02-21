from fastapi import APIRouter, Depends

from app.config import get_settings
from app.schemas.weather import WeatherResponse
from app.services.openweather import OpenWeatherClient


router = APIRouter(prefix="/weather", tags=["weather"])


def get_openweather_client() -> OpenWeatherClient:
    return OpenWeatherClient(settings=get_settings())


@router.get("/tokyo", response_model=WeatherResponse)
def get_tokyo_weather(client: OpenWeatherClient = Depends(get_openweather_client)) -> WeatherResponse:
    return client.fetch_tokyo_weather()
