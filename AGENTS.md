# Repository Guidelines

## Project Structure & Module Organization
This repository includes both planning docs (`requirements.md`, `design.md`, `task.md`) and the current FastAPI implementation.
- `app/main.py`: FastAPI entrypoint.
- `app/config.py`: `.env` loading and settings model.
- `app/routers/weather.py`: weather endpoints (`/weather/tokyo`, `/weather/{city}`).
- `app/services/openweather.py`: OpenWeatherMap client logic.
- `app/schemas/weather.py`: response schema (`WeatherResponse`).
- `tests/test_weather.py`: API tests with mocked external calls.
- `tests/conftest.py`: test import path setup.

Keep new files aligned to the layout in `design.md`: routers in `app/routers/`, service clients in `app/services/`, schemas in `app/schemas/`, and pytest suites in `tests/`.

## Build, Test, and Development Commands
- `python -m venv .venv` then `source .venv/bin/activate` to prepare a local environment.
- `pip install -r requirements.txt` installs runtime and test dependencies.
- `uvicorn app.main:app --reload` runs the API locally with auto-reload (per `design.md`).
- `pytest -q` runs the current test suite.
- `pytest -q tests/test_weather.py` runs Step1/Step2 weather tests only.

## Coding Style & Naming Conventions
- Python 3.11 is assumed; follow PEP 8 with 4-space indentation.
- Use `snake_case` for functions/variables and `PascalCase` for Pydantic models (e.g., `WeatherResponse`).
- Keep FastAPI routers in `app/routers/` and service clients in `app/services/` (see `design.md`).
- No formatter or linter is configured yet; keep diffs clean and consistent.

## Testing Guidelines
- Use `pytest` and `httpx.MockTransport` for external API stubbing as described in `design.md`.
- Name tests with `test_*.py` and functions `test_*` (e.g., `tests/test_weather.py`).
- Cover both success and error paths (e.g., external API non-200, invalid city input).

## Commit & Pull Request Guidelines
- Git history is minimal (only `"仮想環境作成"`), so no strong convention is established. Use short, imperative commit summaries (e.g., "Add weather router").
- PRs should summarize changes, list related tasks from `task.md`, and note endpoint/behavior changes. Add test notes (commands run and results).

## Configuration & Security Tips
- Store secrets in `.env` (see `.env.example`); never commit real API keys.
- If a required env var is missing, fail fast at startup per the `design.md` guidance.
