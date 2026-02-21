# Repository Guidelines

## Project Structure & Module Organization
This repository includes planning docs (`requirements.md`, `design.md`, `task.md`) and an implemented FastAPI app through Step7.
- `app/main.py`: FastAPI entrypoint and exception handler registration.
- `app/config.py`: `.env` loading and settings model.
- `app/errors.py`: app-specific exceptions and FastAPI exception handlers.
- `app/routers/weather.py`: weather and weather comparison endpoints.
- `app/routers/forecast.py`: forecast endpoints.
- `app/services/openweather.py`: OpenWeatherMap client logic and city mapping constants.
- `app/schemas/weather.py`: success response schema (`WeatherResponse`).
- `app/schemas/error.py`: error response schema (`ErrorResponse`).
- `app/schemas/forecast.py`: forecast response schemas (`ForecastResponse`, `ForecastItem`).
- `app/schemas/comparison.py`: comparison request/response schemas.
- `tests/test_weather.py`: weather and compare endpoint tests with `httpx.MockTransport`.
- `tests/test_forecast.py`: forecast endpoint and service validation tests.
- `tests/conftest.py`: test import path setup.

Current implemented endpoints:
- `GET /weather/tokyo`
- `GET /weather/{city}` (`tokyo`, `osaka`, `sapporo`, `nagoya`, `fukuoka`)
- `GET /weather?city=...&lang=...`
- `POST /weather/compare` (`cities`, `lang`)
- `GET /forecast/{city}` (`tokyo`, `osaka`, `sapporo`, `nagoya`, `fukuoka`, optional `cnt`)
- `GET /forecast?city=...&lang=...&cnt=...`

Keep new files aligned to `design.md`: routers in `app/routers/`, service clients in `app/services/`, schemas in `app/schemas/`, pytest suites in `tests/`.

## Build, Test, and Development Commands
- `python -m venv .venv` then `source .venv/bin/activate` to prepare a local environment.
- `pip install -r requirements.txt` installs runtime and test dependencies.
- `uvicorn app.main:app --reload` runs the API locally with auto-reload.
- `pytest -q` runs the current test suite.
- `pytest -q tests/test_weather.py` runs weather API tests only.
- `pytest -q tests/test_forecast.py` runs forecast API tests only.

## Coding Style & Naming Conventions
- Python 3.11 is assumed; follow PEP 8 with 4-space indentation.
- Use `snake_case` for functions/variables and `PascalCase` for Pydantic models (e.g., `WeatherResponse`).
- Keep FastAPI routers in `app/routers/` and service clients in `app/services/`.
- No formatter or linter is configured yet; keep diffs clean and consistent.

## Testing Guidelines
- Use `pytest` and `httpx.MockTransport` for external API stubbing.
- Name tests with `test_*.py` and functions `test_*` (e.g., `tests/test_weather.py`).
- Cover success and error paths:
  - invalid city (`unknown_city`)
  - request validation failures (`request_validation_error`)
  - upstream 404 (`city_not_found`)
  - upstream non-404/connection errors (`external_api_error`)
- For forecast features, cover:
  - `cnt` query validation (router and service)
  - 3-hour interval timestamp expectations
- For compare features, cover:
  - mixed success/error responses
  - duplicate cities behavior
  - compare failure logging (`weather_api.compare`)
- Include log format assertions when changing exception handling.

## Commit & Pull Request Guidelines
- Git history is minimal (only `"仮想環境作成"`), so no strong convention is established. Use short, imperative commit summaries (e.g., "Add weather router").
- PRs should summarize changes, list related tasks from `task.md`, and note endpoint/behavior changes. Add test notes (commands run and results).

## Configuration & Security Tips
- Store secrets in `.env` (see `.env.example`); never commit real API keys.
- If `OPENWEATHERMAP_API_KEY` is missing, app startup should fail fast.
