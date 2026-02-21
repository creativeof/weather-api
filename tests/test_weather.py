import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app
from app.routers.weather import get_openweather_client
from app.services.openweather import OpenWeatherClient


def _override_client(transport: httpx.MockTransport) -> OpenWeatherClient:
    settings = Settings(openweathermap_api_key="test-api-key")
    http_client = httpx.Client(transport=transport)
    return OpenWeatherClient(settings=settings, http_client=http_client)


def test_get_tokyo_weather_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "Tokyo"
        return httpx.Response(
            status_code=200,
            json={
                "name": "Tokyo",
                "main": {"temp": 18.2, "humidity": 60},
                "weather": [{"description": "晴れ"}],
            },
        )

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/weather/tokyo")

    assert response.status_code == 200
    assert response.json() == {
        "city": "Tokyo",
        "temperature": 18.2,
        "weather_description": "晴れ",
        "humidity": 60,
    }

    app.dependency_overrides.clear()


@pytest.mark.parametrize(
    ("lang", "description"),
    [
        ("ja", "曇り"),
        ("en", "cloudy"),
    ],
)
def test_get_weather_query_multilingual_success(lang: str, description: str) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "London"
        assert request.url.params["lang"] == lang
        return httpx.Response(
            status_code=200,
            json={
                "name": "London",
                "main": {"temp": 14.8, "humidity": 81},
                "weather": [{"description": description}],
            },
        )

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/weather", params={"city": "London", "lang": lang})

    assert response.status_code == 200
    assert response.json() == {
        "city": "London",
        "temperature": 14.8,
        "weather_description": description,
        "humidity": 81,
    }

    app.dependency_overrides.clear()


def test_get_weather_query_missing_city_returns_422() -> None:
    with TestClient(app) as client:
        response = client.get("/weather")

    assert response.status_code == 422


def test_get_weather_query_invalid_lang_returns_422() -> None:
    with TestClient(app) as client:
        response = client.get("/weather", params={"city": "Tokyo", "lang": "jpn"})

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("city_path", "city_query", "city_name", "temp", "humidity", "description"),
    [
        ("tokyo", "Tokyo", "Tokyo", 18.2, 60, "晴れ"),
        ("osaka", "Osaka", "Osaka", 20.1, 55, "薄い雲"),
        ("sapporo", "Sapporo", "Sapporo", 6.4, 72, "雪"),
        ("nagoya", "Nagoya", "Nagoya", 17.0, 58, "曇り"),
        ("fukuoka", "Fukuoka", "Fukuoka", 19.3, 66, "小雨"),
    ],
)
def test_get_weather_by_city_supported_cities_success(
    city_path: str,
    city_query: str,
    city_name: str,
    temp: float,
    humidity: int,
    description: str,
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == city_query
        return httpx.Response(
            status_code=200,
            json={
                "name": city_name,
                "main": {"temp": temp, "humidity": humidity},
                "weather": [{"description": description}],
            },
        )

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get(f"/weather/{city_path}")

    assert response.status_code == 200
    assert response.json() == {
        "city": city_name,
        "temperature": temp,
        "weather_description": description,
        "humidity": humidity,
    }

    app.dependency_overrides.clear()


def test_get_weather_by_city_invalid_city_returns_400() -> None:
    with TestClient(app) as client:
        response = client.get("/weather/kyoto")

    assert response.status_code == 400
    assert response.json() == {"detail": "city must be one of: tokyo, osaka, sapporo, nagoya, fukuoka"}


def test_get_tokyo_weather_external_api_error_returns_500() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=503, json={"message": "service unavailable"})

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/weather/tokyo")

    assert response.status_code == 500

    app.dependency_overrides.clear()
