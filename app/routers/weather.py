from fastapi import APIRouter, Depends, Path, Query

from app.config import get_settings
from app.errors import UnknownCityError
from app.schemas.comparison import ComparisonRequest, ComparisonResponse
from app.schemas.weather import WeatherResponse
from app.services.openweather import CITY_NAME_MAPPING, OpenWeatherClient


router = APIRouter(prefix="/weather", tags=["weather"])


def get_openweather_client() -> OpenWeatherClient:
    return OpenWeatherClient(settings=get_settings())


@router.get("/tokyo", response_model=WeatherResponse)
def get_tokyo_weather(client: OpenWeatherClient = Depends(get_openweather_client)) -> WeatherResponse:
    return client.fetch_tokyo_weather()


@router.get("", response_model=WeatherResponse)
def get_weather(
    city: str = Query(..., min_length=1, description="City name (e.g. Tokyo, Osaka, London)"),
    lang: str = Query("ja", pattern="^[a-z]{2}$", description="ISO 639-1 language code"),
    client: OpenWeatherClient = Depends(get_openweather_client),
) -> WeatherResponse:
    return client.fetch_weather(city_name=city, lang=lang)


@router.get("/{city}", response_model=WeatherResponse)
def get_weather_by_city(
    city: str = Path(..., description="City key (tokyo, osaka, sapporo, nagoya, fukuoka)"),
    client: OpenWeatherClient = Depends(get_openweather_client),
) -> WeatherResponse:
    mapped_city = CITY_NAME_MAPPING.get(city)
    if mapped_city is None:
        raise UnknownCityError(
            message="city must be one of: tokyo, osaka, sapporo, nagoya, fukuoka",
            detail={"city": city, "allowed": list(CITY_NAME_MAPPING.keys())},
        )
    return client.fetch_weather(mapped_city)


@router.post("/compare", response_model=ComparisonResponse)
async def compare_weather(
    request: ComparisonRequest,
    client: OpenWeatherClient = Depends(get_openweather_client),
) -> ComparisonResponse:
    cities, errors = await client.fetch_weather_for_cities(request.cities, lang=request.lang)
    return ComparisonResponse(cities=cities, errors=errors)
