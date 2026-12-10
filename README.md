# Chess Master Backend (Modular Monolith)

FastAPI + `python-socketio` (ASGI) + SQLAlchemy 2.0 (asyncpg) + Alembic + PostgreSQL + Redis + `python-chess` / Stockfish, managed with **Poetry**.

## Local Development (Poetry)

```bash
cp .env.example .env
poetry install
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload --port 8000
```

## Quality Checks

```bash
poetry run ruff check .
poetry run mypy app
poetry run pytest
```
