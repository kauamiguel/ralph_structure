# Progress Log

> Updated by the agent after significant work.

## Summary

- Iterations completed: 0
- Current status: **All success criteria complete** — `/healthz`; centralized JSON errors (`error.code`, `error.message`, optional `details` for validation); `pytest -q` passes (auth, expenses, reports, errors).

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

### 2026-04-18 (iteration 4)
- Added `LabelCreate` / `LabelUpdate` / `LabelResponse` in `app/schemas.py`.
- Added `app/api/v1/labels.py`: `POST/GET/PATCH/DELETE /api/v1/labels` (list + by id), scoped to `get_current_user`; duplicate name → 409; missing label → 404; other user’s label → 403.
- Wired labels router in `app/main.py`; `await db.delete(label)` for SQLAlchemy async session.
- `tests/test_labels.py`: CRUD flow, duplicate name, 403 cross-user, 404 missing.
- **Next:** Criterion 5 — full CRUD `/api/v1/expenses` with filters + pagination.

### 2026-04-18 08:26:25
**Session 4 ended** - Agent finished naturally (4 criteria remaining)

### 2026-04-18 08:26:27
**Session 5 started** (model: Auto)

### 2026-04-18 (iteration 5)
- Added `ExpenseCreate` / `ExpenseUpdate` / `ExpenseResponse` in `app/schemas.py` (positive `amount_minor`, ISO-4217 uppercase `currency`, optional `label_id`).
- Added `app/api/v1/expenses.py`: `POST/GET/PATCH/DELETE /api/v1/expenses`; list supports query `from`, `to` (inclusive calendar days, UTC boundaries), `label_id`, `skip`, `limit` (default 50, max 100); orders by `occurred_at` desc; `await db.delete` for async session.
- Create/update validate `label_id` belongs to current user (else 400); other user’s expense → 403; missing → 404.
- Wired expenses router in `app/main.py`; `tests/test_expenses.py` covers CRUD, filters, pagination, cross-user, foreign label.
- **Next:** Criterion 6 — `GET /api/v1/reports/by-label` sums and percentages.

### 2026-04-18 08:27:54
**Session 5 ended** - Agent finished naturally (3 criteria remaining)

### 2026-04-18 08:27:56
**Session 6 started** (model: Auto)

### 2026-04-18 (iteration 6)
- Added `ReportByLabelRow` schema and `app/api/v1/reports.py`: `GET /api/v1/reports/by-label?from=&to=` aggregates `amount_minor` by `(label_id, currency)` with the same UTC inclusive day window as expense lists; `percent_of_period` is share of that currency’s total in the window (handles multiple currencies correctly).
- Wired reports router in `app/main.py`; `tests/test_reports.py` covers percentages and invalid range.
- **Next:** Criterion 7 — health + consistent validation / error shapes across the API.

### 2026-04-18 08:29:52
**Session 6 ended** - Agent signaled complete but criteria remain

### 2026-04-18 08:29:54
**Session 7 started** (model: Auto)

### 2026-04-18 (iteration 7)
- Added `app/errors.py`: `RequestValidationError` → 422 with `error.code` `validation_error` + Pydantic `details`; `HTTPException` → same envelope with machine `code` derived from status (e.g. `conflict`, `unauthorized`).
- Wired `register_exception_handlers(app)` in `app/main.py` (existing `GET /healthz` unchanged).
- `tests/test_errors.py` + updated `tests/test_auth.py` for new body shape; `pytest -q` — 23 tests.
- **Next:** None — task complete per `RALPH_TASK.md`.

### 2026-04-18 08:32:16
**Session 7 ended** - ✅ TASK COMPLETE
