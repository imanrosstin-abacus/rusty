"""Rusty-PI server. Dummy version: only the health endpoint."""

import os
import time

from fastapi import FastAPI

VERSION = os.getenv("APP_VERSION", "dev")
STARTED = time.monotonic()

app = FastAPI(title="rusty-pi", version=VERSION)


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": "rusty-pi",
        "version": VERSION,
        "uptime_seconds": round(time.monotonic() - STARTED, 1),
    }
