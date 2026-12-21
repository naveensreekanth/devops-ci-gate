"""FastAPI health, readiness, and metrics service."""

import os
import time

from fastapi import FastAPI
from fastapi.responses import JSONResponse

START_TIME = time.monotonic()
REQUEST_COUNT = 0

app = FastAPI(title="devops-ci-gate-service", version="0.1.0")


@app.middleware("http")
async def count_requests(request, call_next):
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    return await call_next(request)


@app.get("/healthz")
def healthz():
    return {
        "status": "ok",
        "uptime_s": round(time.monotonic() - START_TIME, 2),
    }


@app.get("/readyz")
def readyz():
    required = [k.strip() for k in os.getenv("REQUIRED_ENV", "").split(",") if k.strip()]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "missing_env": missing},
        )
    return {"status": "ready", "checked_env": len(required)}


@app.get("/metrics")
def metrics():
    return {
        "requests_total": REQUEST_COUNT,
        "uptime_s": round(time.monotonic() - START_TIME, 2),
    }
