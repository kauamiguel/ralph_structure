# Finance API

Multi-user REST backend for a mobile finance app: JWT auth, expenses with labels, and spend-by-label reports. Built with **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.x**, and **Alembic**.

## Requirements

- Python 3.12+
- Docker (optional, for local PostgreSQL via `docker compose`)

## Environment variables

Copy `.env.example` to `.env` and adjust values.

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | SQLAlchemy async URL, e.g. `postgresql+asyncpg://user:pass@host:5432/dbname` |
| `JWT_SECRET` | Secret key used to sign JWT access tokens |
| `JWT_ALGORITHM` | Signing algorithm (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime in minutes |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Start PostgreSQL (example using the bundled Compose file):

```bash
docker compose up -d
```

Ensure `DATABASE_URL` in `.env` matches the database (defaults align with `docker-compose.yml`).

## Database migrations

Apply Alembic migrations:

```bash
alembic upgrade head
```

Create a new migration after model changes (when models exist):

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Run the API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API docs: http://127.0.0.1:8000/docs  
- Health: `GET http://127.0.0.1:8000/healthz`

## Tests

```bash
pytest -q
```
