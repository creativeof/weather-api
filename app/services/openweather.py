import asyncio
import logging
from datetime import UTC, datetime

import httpx

from app.config import Settings
from app.errors import AppError, CityNotFoundError, ExternalAPIError, InvalidParameterError
from app.schemas.error import ErrorResponse
from app.schemas.forecast import ForecastItem, ForecastResponse
from app.schemas.weather import WeatherResponse

CITY_NAME_MAPPING = {
    "tokyo": "Tokyo",
    "osaka": "Osaka",
    "sapporo": "Sapporo",
    "nagoya": "Nagoya",
    "fukuoka": "Fukuoka",
}

logger = logging.getLogger("weather_api.compare")


class OpenWeatherClient:
    def __init__(self, settings: Settings, http_client: httpx.Client | None = None) -> None:
        self._settings = settings
        self._http_client = http_client or httpx.Client(timeout=settings.timeout_seconds)

    def fetch_weather(self, city_name: str, lang: str = "ja") -> WeatherResponse:
        response = self._request_openweather(
            url=self._settings.openweather_base_url,
            params={
                "q": city_name,
                "appid": self._settings.openweathermap_api_key,
                "units": "metric",
                "lang": lang,
            },
            city_name=city_name,
        )

        payload = response.json()
        return WeatherResponse(
            city=payload["name"],
            temperature=payload["main"]["temp"],
            weather_description=payload["weather"][0]["description"],
            humidity=payload["main"]["humidity"],
        )

    def fetch_forecast(self, city_name: str, lang: str = "ja", cnt: int | None = None) -> ForecastResponse:
        if cnt is not None and not 1 <= cnt <= 40:
            raise InvalidParameterError(
                message="cnt must be between 1 and 40",
                detail={"parameter": "cnt", "value": cnt, "min": 1, "max": 40},
            )

        params = {
            "q": city_name,
            "appid": self._settings.openweathermap_api_key,
            "units": "metric",
            "lang": lang,
        }
        if cnt is not None:
            params["cnt"] = cnt

        response = self._request_openweather(
            url=self._settings.openweather_forecast_base_url,
            params=params,
            city_name=city_name,
        )

        payload = response.json()
        items = [
            ForecastItem(
                timestamp=datetime.fromtimestamp(entry["dt"], tz=UTC),
                temperature=entry["main"]["temp"],
                weather_description=entry["weather"][0]["description"],
                humidity=entry["main"]["humidity"],
            )
            for entry in payload["list"]
        ]
        return ForecastResponse(city=payload["city"]["name"], timezone=payload["city"]["timezone"], items=items)

    def fetch_tokyo_weather(self) -> WeatherResponse:
        return self.fetch_weather("Tokyo")

    async def fetch_weather_for_cities(
        self, cities: list[str], lang: str = "ja"
    ) -> tuple[list[WeatherResponse], list[ErrorResponse]]:
        async def _fetch_one(city: str) -> WeatherResponse:
            return await asyncio.to_thread(self.fetch_weather, city, lang)

        tasks = [_fetch_one(city) for city in cities]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        success_items: list[WeatherResponse] = []
        error_items: list[ErrorResponse] = []
        for index, result in enumerate(results):
            city = cities[index]
            if isinstance(result, WeatherResponse):
                success_items.append(result)
                continue

            if isinstance(result, AppError):
                logger.warning(
                    "compare_fetch_failed city=%s error=%s message=%s",
                    city,
                    result.error_code,
                    result.message,
                )
                error_items.append(
                    ErrorResponse(error=result.error_code, message=result.message, detail=result.detail)
                )
                continue

            logger.warning("compare_fetch_failed city=%s error=unexpected_exception", city)
            error_items.append(
                ErrorResponse(
                    error="external_api_error",
                    message="unexpected error while fetching weather",
                    detail={"city": city},
                )
            )

        return success_items, error_items

    def _request_openweather(self, url: str, params: dict[str, str | int], city_name: str) -> httpx.Response:
        try:
            response = self._http_client.get(url, params=params)
            response.raise_for_status()
            return response
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            upstream_body = exc.response.text[:300]
            if status_code == 404:
                raise CityNotFoundError(
                    message=f"city not found: {city_name}",
                    detail={"city": city_name, "status_code": status_code, "upstream_body": upstream_body},
                ) from exc
            raise ExternalAPIError(
                message="failed to fetch weather from external api",
                detail={"city": city_name, "status_code": status_code, "upstream_body": upstream_body},
            ) from exc
        except httpx.RequestError as exc:
            raise ExternalAPIError(
                message="failed to connect to external api",
                detail={"city": city_name, "reason": str(exc)},
            ) from exc
