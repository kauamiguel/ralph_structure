---
task: Build a multi-user FastAPI finance backend for a mobile app (expenses, labels, JWT, reports)
test_command: "pytest -q"
---

# Task: Finance backend (FastAPI + PostgreSQL)

Build a greenfield REST API that powers a mobile finance app: users authenticate with JWT, record expenses in minor currency units with labels for categorization, and query **spend by label** over a date range to spot bottlenecks.

## Requirements

1. **Stack:** FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, Pydantic v2; Python 3.12+
2. **Tenancy:** All domain data scoped by `user_id`; no cross-user access
3. **Auth:** Register/login with hashed passwords; protected routes use Bearer JWT (`Authorization: Bearer <token>`)
4. **Labels:** Per-user unique label names; optional color for the mobile UI
5. **Expenses:** Amount as integer **minor units** (e.g. cents) + ISO-4217 `currency`; `occurred_at`, title, notes; optional `label_id`
6. **API:** Prefix `/api/v1`; list endpoints support filters (date range on `occurred_at`, `label_id`) and pagination
7. **Reporting:** `GET /api/v1/reports/by-label?from=&to=` returns grouped totals and **percent of period total** per label
8. **Ops:** Health endpoint for orchestration; sensible DB indexes; `docker-compose` (or documented Postgres) for local dev

## Success Criteria

1. [x] Project boots with documented env vars (`DATABASE_URL`, `JWT_SECRET`, etc.) and `README` explains setup, migrate, and run
2. [ ] Alembic migrations apply cleanly to PostgreSQL; models include User, Label, Expense with ownership and indexes (`user_id` + `occurred_at`, unique email, unique label name per user)
3. [ ] `POST /api/v1/auth/register` and `POST /api/v1/auth/login` work; `GET /api/v1/auth/me` returns current user with valid Bearer token
4. [ ] Full CRUD for `/api/v1/labels` with per-user uniqueness and 404/403 for other users’ resources
5. [ ] Full CRUD for `/api/v1/expenses` with minor-unit amounts + currency; list filters by `from`/`to` and `label_id` + pagination
6. [ ] `GET /api/v1/reports/by-label` returns correct sums and percentages for the authenticated user over the given window
7. [ ] `GET` health (or `/healthz`) responds; app validates input and returns consistent error shapes
8. [ ] `pytest -q` passes with coverage of auth + at least one expense/report path

## Example Output

```bash
# Health
curl -s http://127.0.0.1:8000/healthz

# Register → login → create label → create expense → report
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/register -H "Content-Type: application/json" -d '{"email":"a@b.com","password":"secret"}'
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login -H "Content-Type: application/json" -d '{"email":"a@b.com","password":"secret"}'
# Use returned token:
curl -s http://127.0.0.1:8000/api/v1/reports/by-label?from=2026-01-01&to=2026-12-31 -H "Authorization: Bearer <token>"
```

---

## Ralph Instructions

1. Work on the next incomplete criterion (marked `[ ]`)
2. Check off completed criteria (change `[ ]` to `[x]`)
3. Run tests after changes (`pytest -q` or the command in frontmatter)
4. Commit your changes frequently
5. When ALL criteria are `[x]`, output: `<ralph>COMPLETE</ralph>`
6. If stuck on the same issue 3+ times, output: `<ralph>GUTTER</ralph>`
