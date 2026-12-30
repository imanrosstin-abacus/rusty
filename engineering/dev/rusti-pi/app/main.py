"""Rusty-PI server: health, the readings of the ESP32's sensors, and the display."""

from __future__ import annotations

import asyncio
import logging
import os
import sqlite3
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import AwareDatetime, BaseModel, Field, ValidationError

from .battery import SIMULATED, UNKNOWN, Battery, Ina219
from .display import Display, Feelings
from .drive import MOVES, Driver, Pin, Wheels
from .events import Events, Latest
from .light import Light
from .sensors import SENSORS, Reading, SensorReader, open_serial
from .simulator import SimulatedPort
from .store import Store
from .surroundings import Settings, Surroundings

VERSION = os.getenv("APP_VERSION", "dev")
STARTED = time.monotonic()
MAX_READINGS = 10_000

logging.basicConfig(format="%(levelname)s: %(name)s: %(message)s")
logging.getLogger("rusty").setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
log = logging.getLogger("rusty")


class Talking(BaseModel):
    awake: bool
    face: Optional[str] = None  # one of the expressions in ../eyes, such as "thinking". Unknown ones look as if idle
    thinking: bool = False  # from before 2026-12-28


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
    surroundings = Surroundings(store, Settings(
        dark_above=float(os.getenv("DARK_ABOVE") or Settings.dark_above),
        temperature_correction=float(
            os.getenv("TEMPERATURE_CORRECTION") or Settings.temperature_correction),
    ))

    bus, pretend = os.getenv("BATTERY_BUS", ""), os.getenv("BATTERY_SIMULATED", "")
    if pretend and pretend not in SIMULATED:
        raise ValueError(f"BATTERY_SIMULATED must be one of {', '.join(SIMULATED)}")
    if pretend:
        log.warning("SIMULATED battery: %s", pretend)
    battery = app.state.battery = Battery((lambda: SIMULATED[pretend]) if pretend else Ina219(bus).read if bus else None)

    app.state.latest = Latest()
    feelings = app.state.feelings = Feelings(surroundings.dark_and_quiet, battery_low=battery.low)

    def tell(event: str) -> None:
        if event == "picked up" or not surroundings.dark_and_quiet():  # a cold room is no reason to wake anyone
            app.state.latest.put(event)

    def feel(event: str) -> None:
        feelings.react({"picked up": "flying", "temperature drop": "cold"}[event])

    events = Events(store, tell, feel)

    def on_reading(reading: Reading) -> None:
        surroundings.add(reading)
        store.add(reading)
        events.add(reading)

    reader = None
    if simulated == "1":
        reader = SensorReader(SimulatedPort, on_reading)
    elif port:
        reader = SensorReader(lambda: open_serial(port), on_reading)
    else:
        log.warning("no ESP32: ESP32_PORT is not set")

    wheels = Wheels(reader.drive if reader else lambda left, right: False, hindrance=battery.hindrance)
    app.state.wheels, app.state.pin = wheels, Pin(os.getenv("DRIVE_PIN", ""))
    app.state.voice = Driver()
    app.state.store, app.state.reader, app.state.simulated = store, reader, simulated == "1"
    app.state.surroundings = surroundings
    screens = os.getenv("DISPLAY_DEVICE", "")
    display = app.state.display = Display(screens, feelings, Light(os.getenv("DISPLAY_LIGHT", ""))) if screens else None
    store.start()
    surroundings.load()
    battery.start()
    if reader:
        reader.start()
    wheels.start()
    if display:
        display.start()
    yield
    wheels.end()
    battery.stop()
    if display:
        display.stop()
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


def display_state() -> str:
    if app.state.display is None:
        return "not set up"
    return "connected" if app.state.display.connected else "disconnected"


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": "rusty-pi",
        "version": VERSION,
        "uptime_seconds": round(time.monotonic() - STARTED, 1),
        "esp32": esp32_state(),
        "display": display_state(),
        "battery": app.state.battery.mode,
        "storage": "ok" if app.state.store.working else "failing",
    }


@app.get("/battery")
async def battery() -> dict:
    """The mode, how full the battery is, and what the battery module measures. Null when it isn't known."""
    return app.state.battery.summary()


@app.put("/talking", status_code=204, response_model=None)
async def talking(now: Talking) -> None:
    """The voice program tells when it wakes up, thinks and stops, and repeats it while it is awake."""
    app.state.feelings.talk(now.awake, now.face or ("thinking" if now.thinking else "listening"))


@app.get("/event")
async def event(request: Request, wait: float = Query(30, ge=0, le=60)) -> dict:
    """What just happened, such as "picked up". Answers at once then, and otherwise with null after `wait` seconds."""
    end = time.monotonic() + wait
    try:
        while time.monotonic() < end and not await request.is_disconnected():
            if happened := app.state.latest.take():
                return {"event": happened}
            await asyncio.sleep(0.2)
    except asyncio.CancelledError:  # the server stops
        pass
    return {"event": None}


class PinMessage(BaseModel):
    pin: str


class Move(PinMessage):
    name: Literal[tuple(MOVES)]


class Speeds(BaseModel):
    """Of the wheels, in percent. Backward is negative."""

    left: int = Field(ge=-100, le=100, strict=True)
    right: int = Field(ge=-100, le=100, strict=True)


@app.get("/drive")
async def drive_page() -> FileResponse:
    return FileResponse(Path(__file__).with_name("drive.html"), headers={"Cache-Control": "no-cache"})


@app.post("/drive/stop", status_code=204, response_model=None)
async def stop() -> None:
    """For everyone, without the PIN."""
    app.state.wheels.stop()


def not_ready() -> str | None:
    """Why the wheels can't turn, or None when they can."""
    reader = app.state.reader
    if reader is None or not reader.connected:
        return "no esp32"
    return "not ready" if reader.wheels is None else None


@app.post("/drive/move")
async def move(wish: Move, request: Request) -> dict:
    """One short movement that ends by itself, for the voice."""
    state = app.state.pin.check(wish.pin, request.client.host if request.client else "")
    if state == "ok":
        state = not_ready() or app.state.wheels.move(app.state.voice, wish.name)
    log.info("spoken command %s: %s", wish.name, state)
    return {"state": state, "seconds": MOVES[wish.name][2] if state == "ok" else 0}


@app.websocket("/drive/control")
async def control(page: WebSocket) -> None:
    """One control page. First it sends {"pin": "..."}, then {"left": 50, "right": 50} 10 times a second while it drives,
    and with zeros once a second while it doesn't. Every message gets an answer, see README.md."""
    await page.accept()
    wheels, address, driver = app.state.wheels, page.client.host if page.client else "", None
    try:
        while True:
            message = await page.receive_text()
            try:
                if driver is None:
                    state = app.state.pin.check(PinMessage.model_validate_json(message).pin, address)
                    if state == "ok":
                        driver = Driver()
                    await page.send_json({"state": state})
                    continue
                speeds = Speeds.model_validate_json(message)
            except ValidationError:
                if driver:
                    wheels.leave(driver)
                await page.send_json({"state": "not understood"})
                continue
            reader = app.state.reader
            if state := not_ready():
                wheels.leave(driver)
                driver = Driver()  # so that it must let go before Rusty moves again
            else:
                state = wheels.drive(driver, speeds.left, speeds.right)
            await page.send_json({"state": state, "wheels": reader and reader.wheels})
    except WebSocketDisconnect:
        pass
    finally:
        if driver:
            wheels.leave(driver)


@app.get("/surroundings")
def surroundings() -> dict:  # not async: SQLite would block the server
    """The summary that the chat agent gets. What is not known is "unknown"."""
    battery = app.state.battery.summary()
    if battery["mode"] == UNKNOWN:  # at the desk there is no battery, so Rusty has nothing to say about it
        return app.state.surroundings.summary()
    level = UNKNOWN if battery["percent"] is None else battery["percent"]
    return {**app.state.surroundings.summary(), "battery": battery["mode"], "battery_pct": level}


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
