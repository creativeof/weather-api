import logging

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


def test_get_weather_query_missing_city_returns_422_with_error_response() -> None:
    with TestClient(app) as client:
        response = client.get("/weather")

    body = response.json()
    assert response.status_code == 422
    assert body["error"] == "request_validation_error"
    assert body["message"] == "request validation failed"
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) > 0


def test_get_weather_query_invalid_lang_returns_422_with_error_response() -> None:
    with TestClient(app) as client:
        response = client.get("/weather", params={"city": "Tokyo", "lang": "jpn"})

    body = response.json()
    assert response.status_code == 422
    assert body["error"] == "request_validation_error"
    assert body["message"] == "request validation failed"
    assert isinstance(body["detail"], list)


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


def test_get_weather_by_city_invalid_city_returns_400_with_error_response() -> None:
    with TestClient(app) as client:
        response = client.get("/weather/kyoto")

    assert response.status_code == 400
    assert response.json() == {
        "error": "unknown_city",
        "message": "city must be one of: tokyo, osaka, sapporo, nagoya, fukuoka",
        "detail": {
            "city": "kyoto",
            "allowed": ["tokyo", "osaka", "sapporo", "nagoya", "fukuoka"],
        },
    }


def test_get_weather_query_city_not_found_returns_404_with_error_response() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=404, json={"cod": "404", "message": "city not found"})

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/weather", params={"city": "東京", "lang": "ja"})

    assert response.status_code == 404
    body = response.json()
    assert body["error"] == "city_not_found"
    assert body["message"] == "city not found: 東京"
    assert body["detail"]["city"] == "東京"
    assert body["detail"]["status_code"] == 404

    app.dependency_overrides.clear()


def test_get_tokyo_weather_external_api_error_returns_502_with_error_response() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=503, json={"message": "service unavailable"})

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/weather/tokyo")

    assert response.status_code == 502
    body = response.json()
    assert body["error"] == "external_api_error"
    assert body["message"] == "failed to fetch weather from external api"
    assert body["detail"]["city"] == "Tokyo"
    assert body["detail"]["status_code"] == 503

    app.dependency_overrides.clear()


def test_error_log_format_for_unknown_city(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.ERROR, logger="weather_api.errors")

    with TestClient(app) as client:
        response = client.get("/weather/kyoto")

    assert response.status_code == 400
    messages = [record.getMessage() for record in caplog.records]
    assert any(
        "app_error error=unknown_city status=400 path=/weather/kyoto" in message for message in messages
    )


def test_post_weather_compare_mixed_success_and_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        city = request.url.params["q"]
        if city == "Tokyo":
            return httpx.Response(
                status_code=200,
                json={
                    "name": "Tokyo",
                    "main": {"temp": 21.0, "humidity": 50},
                    "weather": [{"description": "clear sky"}],
                },
            )
        return httpx.Response(status_code=404, json={"cod": "404", "message": "city not found"})

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.post("/weather/compare", json={"cities": ["Tokyo", "Atlantis"], "lang": "en"})

    assert response.status_code == 200
    body = response.json()
    assert body["cities"] == [
        {
            "city": "Tokyo",
            "temperature": 21.0,
            "weather_description": "clear sky",
            "humidity": 50,
        }
    ]
    assert len(body["errors"]) == 1
    assert body["errors"][0]["error"] == "city_not_found"
    assert body["errors"][0]["detail"]["city"] == "Atlantis"

    app.dependency_overrides.clear()


def test_post_weather_compare_allows_duplicate_cities() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "Tokyo"
        return httpx.Response(
            status_code=200,
            json={
                "name": "Tokyo",
                "main": {"temp": 22.0, "humidity": 49},
                "weather": [{"description": "few clouds"}],
            },
        )

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.post("/weather/compare", json={"cities": ["Tokyo", "Tokyo"], "lang": "en"})

    assert response.status_code == 200
    body = response.json()
    assert len(body["cities"]) == 2
    assert body["errors"] == []
    assert body["cities"][0]["city"] == "Tokyo"
    assert body["cities"][1]["city"] == "Tokyo"

    app.dependency_overrides.clear()


def test_compare_logs_failed_city(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING, logger="weather_api.compare")

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.params["q"] == "Tokyo":
            return httpx.Response(
                status_code=200,
                json={
                    "name": "Tokyo",
                    "main": {"temp": 18.0, "humidity": 60},
                    "weather": [{"description": "晴れ"}],
                },
            )
        return httpx.Response(status_code=404, json={"cod": "404", "message": "city not found"})

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.post("/weather/compare", json={"cities": ["Tokyo", "NoSuchCity"], "lang": "ja"})

    assert response.status_code == 200
    messages = [record.getMessage() for record in caplog.records]
    assert any("compare_fetch_failed city=NoSuchCity error=city_not_found" in message for message in messages)

    app.dependency_overrides.clear()
