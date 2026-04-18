from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.expenses import router as expenses_router
from app.api.v1.labels import router as labels_router
from app.api.v1.reports import router as reports_router
from app.config import settings
from app.errors import register_exception_handlers

app = FastAPI(
    title="Finance API",
    version="0.1.0",
    description="Multi-user finance backend for a mobile app.",
)

register_exception_handlers(app)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(labels_router, prefix="/api/v1")
app.include_router(expenses_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Orchestration / load-balancer health check."""
    # Settings imported so misconfiguration fails fast when expanded (JWT, DB, etc.)
    _ = settings.jwt_secret
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "finance-api", "docs": "/docs"}
