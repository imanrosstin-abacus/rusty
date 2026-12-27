"""Sums up the readings for the chat agent, which gets this with every message.

This is where a reading gets a meaning, such as "dark". See ../../../../design/phase-1-sense.md.
"""

from __future__ import annotations

import logging
import sqlite3
import time
from dataclasses import dataclass

from .sensors import Reading
from .store import Store

log = logging.getLogger("rusty.surroundings")

UNKNOWN = "unknown"
MAX_AGE_S = 60
QUIET_S = 5 * 60  # without movement
TREND_S = 30 * 60
TREND_WINDOW_S = 5 * 60  # the older temperature is the average of these 5 minutes


@dataclass(frozen=True)
class Settings:
    dark_above: float = 2500  # the light sensor gives a high number in the dark
    temperature_correction: float = 0  # added to what the DHT11 says


class Surroundings:
    def __init__(self, store: Store, settings: Settings):
        self._store = store
        self._settings = settings
        self._latest: dict[str, Reading] = {}
        self._last_motion: float | None = None

    def load(self) -> None:
        """Finds the last movement of an earlier run. Start the store first."""
        try:
            self._last_motion = self._store.last_time("motion", 1)
        except sqlite3.Error as e:
            log.error("can't look up the last movement: %s", e)

    def add(self, reading: Reading) -> None:
        self._latest[reading.sensor] = reading
        if reading.sensor == "motion" and reading.value == 1:
            self._last_motion = reading.time

    def summary(self) -> dict:
        now = time.time()
        temperature = self._fresh("temperature", now)
        humidity = self._fresh("humidity", now)
        light = self._fresh("light", now)
        tilt = self._fresh("tilt", now)
        correction = self._settings.temperature_correction
        return {
            "time": time.strftime("%a %H:%M", time.localtime(now)),
            "temperature_c": UNKNOWN if temperature is None else round(temperature + correction),
            "temperature_change_30min_c": self._change(temperature, now),
            "humidity_pct": UNKNOWN if humidity is None else round(humidity),
            "light": UNKNOWN if light is None
            else "dark" if light > self._settings.dark_above else "bright",
            "last_motion_s": self._since_motion(now),
            "being_held": UNKNOWN if tilt is None else tilt == 0,
        }

    def dark_and_quiet(self) -> bool:
        """Then Rusty closes its eyes. False when it isn't known."""
        now = time.time()
        light, since = self._fresh("light", now), self._since_motion(now)
        return light is not None and light > self._settings.dark_above and isinstance(since, int) and since >= QUIET_S

    def _fresh(self, sensor: str, now: float) -> float | None:
        reading = self._latest.get(sensor)
        return reading.value if reading and now - reading.time <= MAX_AGE_S else None

    def _change(self, temperature: float | None, now: float) -> int | str:
        if temperature is None:
            return UNKNOWN
        end = now - TREND_S
        try:
            before = self._store.average("temperature", end - TREND_WINDOW_S, end)
        except sqlite3.Error as e:
            log.error("can't look up the older temperature: %s", e)
            return UNKNOWN
        return UNKNOWN if before is None else round(temperature - before)

    def _since_motion(self, now: float) -> int | str:
        if self._fresh("motion", now) is None:
            return UNKNOWN
        if self._last_motion is None:
            return "none"
        return max(0, round(now - self._last_motion))
