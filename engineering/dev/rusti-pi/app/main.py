"""Rusty-PI server: health, and the readings of the ESP32's sensors."""

from __future__ import annotations

import logging
import os
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .sensors import SensorReader, open_serial
from .simulator import SimulatedPort

VERSION = os.getenv("APP_VERSION", "dev")
STARTED = time.monotonic()

logging.basicConfig(format="%(levelname)s: %(name)s: %(message)s")
logging.getLogger("rusty").setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
log = logging.getLogger("rusty")


def make_reader() -> tuple[SensorReader | None, bool]:
    """Returns the reader, and whether its readings are invented."""
    port = os.getenv("ESP32_PORT", "")
    simulated = os.getenv("ESP32_SIMULATED", "")
    if simulated not in ("", "0", "1"):
        raise ValueError("ESP32_SIMULATED must be 0 or 1")
    if simulated == "1":
        if port:
            raise ValueError("set ESP32_PORT or ESP32_SIMULATED, not both")
        log.warning("SIMULATED ESP32: all readings are invented")
        return SensorReader(SimulatedPort), True
    if port:
        return SensorReader(lambda: open_serial(port)), False
    log.warning("no ESP32: ESP32_PORT is not set")
    return None, False


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.reader, app.state.simulated = make_reader()
    if app.state.reader:
        app.state.reader.start()
    yield
    if app.state.reader:
        app.state.reader.stop()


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
    }
