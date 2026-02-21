import httpx

from app.config import Settings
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

        payload = response.json()
        return WeatherResponse(
            city=payload["name"],
            temperature=payload["main"]["temp"],
            weather_description=payload["weather"][0]["description"],
            humidity=payload["main"]["humidity"],
        )

    def fetch_tokyo_weather(self) -> WeatherResponse:
        return self.fetch_weather("Tokyo")
