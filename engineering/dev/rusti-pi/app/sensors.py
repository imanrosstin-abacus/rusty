"""Reads the ESP32's JSON lines and keeps the latest reading of every sensor.

The line format is described in ../../esp32/README.md.
"""

from __future__ import annotations  # the Mac has Python 3.9

import json
import glob
import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

import serial

log = logging.getLogger("rusty.sensors")

RETRY_S = 2  # between two attempts to open the port
SILENCE_S = 30  # the ESP32 sends a heartbeat every 10 s, so then something is wrong
MAX_LINE = 1000  # bytes
MAX_SKIPPED = 5  # broken lines a minute that go to the log

# Sensor: unit, lowest and highest possible value
SENSORS = {
    "temperature": ("C", -40, 80),
    "humidity": ("%", 0, 100),
    "light": ("raw", 0, 4095),
    "tilt": ("bool", 0, 1),
    "motion": ("bool", 0, 1),
}


@dataclass(frozen=True)
class Reading:
    sensor: str
    value: float | None  # None: the sensor failed, and error says why
    unit: str
    error: str | None
    time: float  # when it arrived, in seconds since 1970


class Port(Protocol):
    # Returns what came within a second: a line, a part of one, or b""
    def readline(self, size: int, /) -> bytes: ...
    def close(self) -> None: ...


def open_serial(name: str) -> Port:
    """The name can be a pattern such as /dev/ttyUSB*, because the number can change when it is plugged in again."""
    name = next(iter(sorted(glob.glob(name))), name)
    port = serial.Serial(name, 115200, timeout=1, exclusive=True)
    try:
        port.rts = False  # RTS before DTR, so that the ESP32 does not restart
        port.dtr = False
        time.sleep(0.5)
        port.reset_input_buffer()  # the Mac can hold a lot of old text
    except BaseException:
        port.close()
        raise
    return port


def parse(line: bytes, now: float) -> Reading | dict:
    """Returns a Reading, or the message itself for other types. Raises ValueError if it is broken."""
    try:
        message = json.loads(line)
    except (ValueError, RecursionError):
        raise ValueError("not JSON") from None
    if not isinstance(message, dict) or not isinstance(message.get("type"), str):
        raise ValueError("no type")
    if message["type"] != "reading":
        return message

    sensor, value, error = message.get("sensor"), message.get("value"), message.get("error")
    if not isinstance(sensor, str) or sensor not in SENSORS:
        raise ValueError("unknown sensor")
    unit, low, high = SENSORS[sensor]
    if message.get("unit") != unit:
        raise ValueError("wrong unit")
    if "value" not in message:
        raise ValueError("no value")
    if value is None:
        return Reading(sensor, None, unit, str(error or "unknown"), now)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError("impossible value")
    return Reading(sensor, value, unit, None, now)


class SensorReader:
    """Runs in the background, and opens the port again whenever it is lost."""

    def __init__(self, open_port: Callable[[], Port], on_reading: Callable[[Reading], None]):
        self.latest: dict[str, Reading] = {}
        self.connected = False
        self._open_port = open_port
        self._on_reading = on_reading
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="sensors", daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=5)

    def _run(self) -> None:
        last_problem = None
        while not self._stop.is_set():
            try:
                port = self._open_port()
            except Exception as e:  # nothing may end this thread
                if str(e) != last_problem:  # not every 2 seconds
                    log.warning("ESP32 not available, still trying: %s", e)
                    last_problem = str(e)
            else:
                last_problem = None
                log.info("ESP32 connected")
                self.connected = True
                try:
                    self._read(port)
                except Exception as e:
                    log.warning("ESP32 lost: %s", e)
                finally:
                    self.connected = False
                    try:
                        port.close()
                    except Exception as e:
                        log.warning("closing the port failed: %s", e)
            self._stop.wait(RETRY_S)

    def _read(self, port: Port) -> None:
        seen: set[str] = set()
        heard = time.monotonic()
        first = True
        line = b""
        skipped, minute = 0, heard
        while not self._stop.is_set():
            part = port.readline(MAX_LINE)
            now = time.monotonic()
            if now - minute >= 60:
                if skipped > MAX_SKIPPED:
                    log.warning("skipped %d lines in the last minute", skipped)
                skipped, minute = 0, now
            if not part:
                if now - heard > SILENCE_S:
                    raise TimeoutError(f"silent for {SILENCE_S} seconds")
                continue
            heard = now
            line += part
            if not line.endswith(b"\n") and len(line) < MAX_LINE:
                continue  # the rest comes later
            complete, line = line, b""
            try:
                message = parse(complete, time.time())
            except ValueError as e:
                if not first:  # the first one is often only half a line
                    skipped += 1
                    if skipped <= MAX_SKIPPED:
                        log.warning("skipped a line, %s: %r", e, complete[:200])
                continue
            finally:
                first = False
            if isinstance(message, Reading):
                self._keep(message, new=message.sensor not in seen)
                seen.add(message.sensor)
            elif message["type"] == "start":
                log.info("ESP32 started, firmware %s", message.get("firmware"))

    def _keep(self, reading: Reading, new: bool) -> None:
        before = self.latest.get(reading.sensor)
        self.latest[reading.sensor] = reading
        self._on_reading(reading)
        # Only what is new goes to the normal log, to spare the SD card.
        changed = new or before is None or before.error != reading.error
        log.log(
            logging.INFO if changed else logging.DEBUG,
            "%s: %s", reading.sensor, reading.error or f"{reading.value} {reading.unit}",
        )
