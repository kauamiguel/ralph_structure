from fastapi import FastAPI

from app.config import settings

app = FastAPI(
    title="Finance API",
    version="0.1.0",
    description="Multi-user finance backend for a mobile app.",
)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Orchestration / load-balancer health check."""
    # Settings imported so misconfiguration fails fast when expanded (JWT, DB, etc.)
    _ = settings.jwt_secret
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "finance-api", "docs": "/docs"}
