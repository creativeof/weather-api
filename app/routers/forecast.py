from fastapi import APIRouter, Depends, Path, Query

from app.config import get_settings
from app.errors import UnknownCityError
from app.schemas.forecast import ForecastResponse
from app.services.openweather import CITY_NAME_MAPPING, OpenWeatherClient


router = APIRouter(prefix="/forecast", tags=["forecast"])


def get_openweather_client() -> OpenWeatherClient:
    return OpenWeatherClient(settings=get_settings())


@router.get("/{city}", response_model=ForecastResponse)
def get_forecast_by_city(
    city: str = Path(..., description="City key (tokyo, osaka, sapporo, nagoya, fukuoka)"),
    cnt: int | None = Query(None, ge=1, le=40, description="Number of forecast items (1-40)"),
    client: OpenWeatherClient = Depends(get_openweather_client),
) -> ForecastResponse:
    mapped_city = CITY_NAME_MAPPING.get(city)
    if mapped_city is None:
        raise UnknownCityError(
            message="city must be one of: tokyo, osaka, sapporo, nagoya, fukuoka",
            detail={"city": city, "allowed": list(CITY_NAME_MAPPING.keys())},
        )
    return client.fetch_forecast(city_name=mapped_city, cnt=cnt)


@router.get("", response_model=ForecastResponse)
def get_forecast(
    city: str = Query(..., min_length=1, description="City name (e.g. Tokyo, Osaka, London)"),
    lang: str = Query("ja", pattern="^[a-z]{2}$", description="ISO 639-1 language code"),
    cnt: int | None = Query(None, ge=1, le=40, description="Number of forecast items (1-40)"),
    client: OpenWeatherClient = Depends(get_openweather_client),
) -> ForecastResponse:
    return client.fetch_forecast(city_name=city, lang=lang, cnt=cnt)
