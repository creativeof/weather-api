# Repository Guidelines

## Project Structure & Module Organization
This repository currently contains planning documents: `requirements.md`, `design.md`, and `task.md`, plus dependency pins in `requirements.txt`. Implementation is expected to follow the layout in `design.md`:
`app/` for FastAPI code (e.g., `app/main.py`, `app/routers/`, `app/services/`, `app/schemas/`), and `tests/` for pytest suites. Keep new files within that structure so the guide and tasks remain aligned.

## Build, Test, and Development Commands
- `python -m venv .venv` then `source .venv/bin/activate` to prepare a local environment.
- `pip install -r requirements.txt` installs runtime and test dependencies.
- `uvicorn app.main:app --reload` runs the API locally with auto-reload (per `design.md`).
- `pytest` runs the test suite (expected under `tests/`).

## Coding Style & Naming Conventions
- Python 3.11 is assumed; follow PEP 8 with 4-space indentation.
- Use `snake_case` for functions/variables and `PascalCase` for Pydantic models (e.g., `WeatherResponse`).
- Keep FastAPI routers in `app/routers/` and service clients in `app/services/` (see `design.md`).
- No formatter or linter is configured yet; keep diffs clean and consistent.

## Testing Guidelines
- Use `pytest` and `httpx.MockTransport` for external API stubbing as described in `design.md`.
- Name tests with `test_*.py` and functions `test_*` (e.g., `tests/test_weather.py`).
- Cover error paths and validation rules alongside success cases.

## Commit & Pull Request Guidelines
- Git history is minimal (only `"仮想環境作成"`), so no strong convention is established. Use short, imperative commit summaries (e.g., "Add weather router").
- PRs should summarize changes, list related tasks from `task.md`, and note any new endpoints or behavior changes. Add test notes (what ran, what failed).

## Configuration & Security Tips
- Store secrets in `.env` (see `.env.example`); never commit real API keys.
- If a required env var is missing, fail fast at startup per the `design.md` guidance.
