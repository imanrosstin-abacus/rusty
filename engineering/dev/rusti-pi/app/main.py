"""Rusty-PI server: health, and the readings of the ESP32's sensors."""

from __future__ import annotations

import logging
import os
import sqlite3
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import AwareDatetime

from .sensors import SENSORS, SensorReader, open_serial
from .simulator import SimulatedPort
from .store import Store

VERSION = os.getenv("APP_VERSION", "dev")
STARTED = time.monotonic()
MAX_READINGS = 10_000

logging.basicConfig(format="%(levelname)s: %(name)s: %(message)s")
logging.getLogger("rusty").setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
log = logging.getLogger("rusty")

Sensor = Enum("Sensor", {name: name for name in SENSORS}, type=str)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    port = os.getenv("ESP32_PORT", "")
    simulated = os.getenv("ESP32_SIMULATED") or "0"
    database = Path(os.getenv("DATABASE", "rusty.db"))
    if simulated not in ("0", "1"):
        raise ValueError("ESP32_SIMULATED must be 0 or 1")
    if simulated == "1":
        if port:
            raise ValueError("set ESP32_PORT or ESP32_SIMULATED, not both")
        log.warning("SIMULATED ESP32: all readings are invented")
        # Invented readings must never mix with real ones.
        database = database.with_name(f"simulated-{database.name}")

    store = Store(database)
    reader = None
    if simulated == "1":
        reader = SensorReader(SimulatedPort, store.add)
    elif port:
        reader = SensorReader(lambda: open_serial(port), store.add)
    else:
        log.warning("no ESP32: ESP32_PORT is not set")

    app.state.store, app.state.reader, app.state.simulated = store, reader, simulated == "1"
    store.start()
    if reader:
        reader.start()
    yield
    if reader:
        reader.stop()
    store.stop()


app = FastAPI(title="rusty-pi", version=VERSION, lifespan=lifespan)


def esp32_state() -> str:
    if app.state.reader is None:
        return "not set up"
    if app.state.simulated:
        return "simulated"
    return "connected" if app.state.reader.connected else "disconnected"


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": "rusty-pi",
        "version": VERSION,
        "uptime_seconds": round(time.monotonic() - STARTED, 1),
        "esp32": esp32_state(),
        "storage": "ok" if app.state.store.working else "failing",
    }


@app.get("/readings")
def readings(  # not async: SQLite would block the server
    sensor: Sensor,
    since: Optional[AwareDatetime] = None,
    limit: int = Query(1000, ge=1, le=MAX_READINGS),
) -> dict:
    """Stored readings, oldest first. Without `since`: the last hour."""
    start = since.timestamp() if since else time.time() - 3600
    try:
        rows = app.state.store.read(sensor.value, start, limit + 1)
    except sqlite3.Error as e:
        log.error("can't read the database: %s", e)
        raise HTTPException(503, "the stored readings are not available") from e
    return {
        "sensor": sensor.value,
        "unit": SENSORS[sensor.value][0],
        "simulated": app.state.simulated,
        "readings": [
            {
                "time": datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="milliseconds"),
                "value": value,
                **({"error": error} if error else {}),
            }
            for t, value, error in rows[:limit]
        ],
        "more": len(rows) > limit,
    }
