# Repository Guidelines

## Project Structure & Module Organization
This repository includes planning docs (`requirements.md`, `design.md`, `task.md`) and an implemented FastAPI app through Step5.
- `app/main.py`: FastAPI entrypoint and exception handler registration.
- `app/config.py`: `.env` loading and settings model.
- `app/errors.py`: app-specific exceptions and FastAPI exception handlers.
- `app/routers/weather.py`: weather endpoints.
- `app/services/openweather.py`: OpenWeatherMap client logic and city mapping constants.
- `app/schemas/weather.py`: success response schema (`WeatherResponse`).
- `app/schemas/error.py`: error response schema (`ErrorResponse`).
- `tests/test_weather.py`: endpoint tests with `httpx.MockTransport`.
- `tests/conftest.py`: test import path setup.

Current implemented endpoints:
- `GET /weather/tokyo`
- `GET /weather/{city}` (`tokyo`, `osaka`, `sapporo`, `nagoya`, `fukuoka`)
- `GET /weather?city=...&lang=...`

Keep new files aligned to `design.md`: routers in `app/routers/`, service clients in `app/services/`, schemas in `app/schemas/`, pytest suites in `tests/`.

## Build, Test, and Development Commands
- `python -m venv .venv` then `source .venv/bin/activate` to prepare a local environment.
- `pip install -r requirements.txt` installs runtime and test dependencies.
- `uvicorn app.main:app --reload` runs the API locally with auto-reload.
- `pytest -q` runs the current test suite.
- `pytest -q tests/test_weather.py` runs weather API tests only.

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
- Include log format assertions when changing exception handling.

## Commit & Pull Request Guidelines
- Git history is minimal (only `"仮想環境作成"`), so no strong convention is established. Use short, imperative commit summaries (e.g., "Add weather router").
- PRs should summarize changes, list related tasks from `task.md`, and note endpoint/behavior changes. Add test notes (commands run and results).

## Configuration & Security Tips
- Store secrets in `.env` (see `.env.example`); never commit real API keys.
- If `OPENWEATHERMAP_API_KEY` is missing, app startup should fail fast.
