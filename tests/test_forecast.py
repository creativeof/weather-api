from datetime import datetime

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.errors import InvalidParameterError
from app.main import app
from app.routers.forecast import get_openweather_client
from app.services.openweather import OpenWeatherClient


def _override_client(transport: httpx.MockTransport) -> OpenWeatherClient:
    settings = Settings(openweathermap_api_key="test-api-key")
    http_client = httpx.Client(transport=transport)
    return OpenWeatherClient(settings=settings, http_client=http_client)


def _build_forecast_payload(city_name: str, timezone: int = 32400) -> dict:
    base_dt = 1735689600
    return {
        "city": {"name": city_name, "timezone": timezone},
        "list": [
            {
                "dt": base_dt,
                "main": {"temp": 10.0, "humidity": 70},
                "weather": [{"description": "晴れ"}],
            },
            {
                "dt": base_dt + 10800,
                "main": {"temp": 11.2, "humidity": 68},
                "weather": [{"description": "曇り"}],
            },
            {
                "dt": base_dt + 21600,
                "main": {"temp": 12.1, "humidity": 66},
                "weather": [{"description": "小雨"}],
            },
        ],
    }


def test_get_forecast_by_city_success_with_3hour_intervals() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "Tokyo"
        assert request.url.params["cnt"] == "3"
        return httpx.Response(status_code=200, json=_build_forecast_payload("Tokyo"))

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/forecast/tokyo", params={"cnt": 3})

    assert response.status_code == 200
    body = response.json()
    assert body["city"] == "Tokyo"
    assert body["timezone"] == 32400
    assert len(body["items"]) == 3

    timestamps = [datetime.fromisoformat(item["timestamp"]) for item in body["items"]]
    assert int((timestamps[1] - timestamps[0]).total_seconds()) == 10800
    assert int((timestamps[2] - timestamps[1]).total_seconds()) == 10800

    app.dependency_overrides.clear()


def test_get_forecast_query_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "London"
        assert request.url.params["lang"] == "en"
        assert request.url.params["cnt"] == "2"
        payload = _build_forecast_payload("London", timezone=0)
        payload["list"] = payload["list"][:2]
        return httpx.Response(status_code=200, json=payload)

    app.dependency_overrides[get_openweather_client] = lambda: _override_client(httpx.MockTransport(handler))

    with TestClient(app) as client:
        response = client.get("/forecast", params={"city": "London", "lang": "en", "cnt": 2})

    assert response.status_code == 200
    body = response.json()
    assert body["city"] == "London"
    assert body["timezone"] == 0
    assert len(body["items"]) == 2

    app.dependency_overrides.clear()


def test_get_forecast_by_city_invalid_city_returns_400() -> None:
    with TestClient(app) as client:
        response = client.get("/forecast/kyoto")

    assert response.status_code == 400
    assert response.json()["error"] == "unknown_city"


def test_get_forecast_invalid_cnt_returns_422() -> None:
    with TestClient(app) as client:
        response = client.get("/forecast", params={"city": "Tokyo", "cnt": 0})

    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "request_validation_error"


def test_fetch_forecast_service_cnt_validation() -> None:
    settings = Settings(openweathermap_api_key="test-api-key")
    client = OpenWeatherClient(settings=settings, http_client=httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200, json={}))))

    with pytest.raises(InvalidParameterError):
        client.fetch_forecast(city_name="Tokyo", cnt=41)
