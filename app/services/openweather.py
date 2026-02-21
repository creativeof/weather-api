import httpx

from app.config import Settings
from app.errors import CityNotFoundError, ExternalAPIError
from app.schemas.weather import WeatherResponse

CITY_NAME_MAPPING = {
    "tokyo": "Tokyo",
    "osaka": "Osaka",
    "sapporo": "Sapporo",
    "nagoya": "Nagoya",
    "fukuoka": "Fukuoka",
}


class OpenWeatherClient:
    def __init__(self, settings: Settings, http_client: httpx.Client | None = None) -> None:
        self._settings = settings
        self._http_client = http_client or httpx.Client(timeout=settings.timeout_seconds)

    def fetch_weather(self, city_name: str, lang: str = "ja") -> WeatherResponse:
        try:
            response = self._http_client.get(
                self._settings.openweather_base_url,
                params={
                    "q": city_name,
                    "appid": self._settings.openweathermap_api_key,
                    "units": "metric",
                    "lang": lang,
                },
            )
            response.raise_for_status()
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

        payload = response.json()
        return WeatherResponse(
            city=payload["name"],
            temperature=payload["main"]["temp"],
            weather_description=payload["weather"][0]["description"],
            humidity=payload["main"]["humidity"],
        )

    def fetch_tokyo_weather(self) -> WeatherResponse:
        return self.fetch_weather("Tokyo")
