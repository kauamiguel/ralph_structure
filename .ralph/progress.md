# Progress Log

> Updated by the agent after significant work.

## Summary

- Iterations completed: 0
- Current status: Criteria 1–3 done — JWT auth (`/api/v1/auth/register`, `/login`, `/me`), async sessions, bcrypt + jose; tests use SQLite override

## How This Works

Progress is tracked in THIS FILE, not in LLM context.
When context is rotated (fresh agent), the new agent reads this file.
This is how Ralph maintains continuity across iterations.

## Session History


### 2026-04-18 08:17:40
**Session 1 started** (model: Auto)

### 2026-04-18 (iteration 1)
- Added Python project (`pyproject.toml`, editable install) with FastAPI, SQLAlchemy, Alembic, JWT/passlib deps for upcoming work.
- `app/config.py` + `.env.example` document `DATABASE_URL`, `JWT_SECRET`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`.
- `app/main.py`: `GET /` and `GET /healthz`.
- `docker-compose.yml` for local Postgres; `README.md` covers venv, deps, compose, `alembic upgrade head`, `uvicorn`, tests.
- Alembic async `env.py` + baseline revision `0001_initial` (no tables yet — criterion 2 will add models).
- `tests/test_health.py`; `pytest -q` passes.
- **Next:** Criterion 2 — User/Label/Expense models, indexes, migrations applying to PostgreSQL.

### 2026-04-18 (iteration 2)
- Added `app/models.py`: `User` (unique `email`), `Label` (`uq_labels_user_name` per user), `Expense` (minor units, ISO currency, `occurred_at`, optional `label_id`, composite index `ix_expenses_user_occurred` on `user_id` + `occurred_at`).
- `alembic/env.py`: `target_metadata = Base.metadata` for autogenerate.
- `alembic/versions/0002_domain_tables.py`: creates tables and indexes matching models.
- `tests/test_models.py`: asserts tables, uniqueness, and composite index names.
- **Next:** Criterion 3 — `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me` with JWT.

### 2026-04-18 08:20:22
**Session 1 ended** - Agent signaled complete but criteria remain

### 2026-04-18 08:20:24
**Session 2 started** (model: Auto)

### 2026-04-18 08:21:59
**Session 2 ended** - Agent signaled complete but criteria remain

### 2026-04-18 08:22:01
**Session 3 started** (model: Auto)

### 2026-04-18 (iteration 3)
- Added `app/database.py` (async engine + `get_db`), `app/security.py` (bcrypt + JWT), `app/schemas.py` (EmailStr register/login + responses).
- Added `app/api/deps.py` (`HTTPBearer` + `get_current_user`) and `app/api/v1/auth.py` (register 201, login token, `/me`).
- Wired `app.include_router(..., prefix="/api/v1")`; emails normalized to lowercase on register/login.
- `tests/conftest.py` + `tests/test_auth.py` (SQLite in-memory + dependency override); `email-validator` + `aiosqlite` deps.
- **Next:** Criterion 4 — full CRUD `/api/v1/labels` with per-user uniqueness and 404/403 for other users’ resources.

### 2026-04-18 08:24:12
**Session 3 ended** - Agent signaled complete but criteria remain

### 2026-04-18 08:24:14
**Session 4 started** (model: Auto)
