import httpx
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


def test_get_weather_by_city_osaka_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "Osaka"
        return httpx.Response(
            status_code=200,
            json={
                "name": "Osaka",
                "main": {"temp": 20.1, "humidity": 55},
                "weather": [{"description": "薄い雲"}],
            },
        )

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/weather/osaka")

    assert response.status_code == 200
    assert response.json() == {
        "city": "Osaka",
        "temperature": 20.1,
        "weather_description": "薄い雲",
        "humidity": 55,
    }

    app.dependency_overrides.clear()


def test_get_weather_by_city_invalid_city_returns_400() -> None:
    with TestClient(app) as client:
        response = client.get("/weather/kyoto")

    assert response.status_code == 400
    assert response.json() == {"detail": "city must be one of: tokyo, osaka"}


def test_get_tokyo_weather_external_api_error_returns_500() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=503, json={"message": "service unavailable"})

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/weather/tokyo")

    assert response.status_code == 500

    app.dependency_overrides.clear()
