from __future__ import annotations

from fastapi import FastAPI, Query

from .settings import Settings
from .storage import query_latest, summary


app = FastAPI(title="SmartGuard AI API", version="1.0.0")
settings = Settings()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "smartguard-api"}


@app.get("/summary")
def get_summary() -> dict:
    return summary(settings.database_url)


@app.get("/measurements")
def measurements(limit: int = Query(default=200, ge=1, le=5000)) -> list[dict]:
    return query_latest(settings.database_url, limit=limit)


@app.get("/alerts")
def alerts(limit: int = Query(default=100, ge=1, le=1000)) -> list[dict]:
    return query_latest(settings.database_url, limit=limit, alerts_only=True)

