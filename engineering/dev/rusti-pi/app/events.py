"""Notices when something happens, so that Rusty can speak first."""

from __future__ import annotations

import logging
import sqlite3
import threading
import time
from collections import deque
from collections.abc import Callable

from .sensors import Reading
from .store import Store
from .surroundings import MAX_AGE_S, TREND_S, TREND_WINDOW_S

log = logging.getLogger("rusty.events")

QUIET_S = 10 * 60  # at most one sentence in this time, across all events
DROP_C = 3  # in 30 minutes. The DHT11 jumps by 1 degree on its own
REARM_C = 2  # below this drop, a new one counts again
COLD_READINGS = 3  # the drop must show in this many readings in a row

FRESH_S = 10  # later, a sentence about it makes no sense


class Latest:
    """Keeps the last event until the voice program takes it. That program has the sentences."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._event: tuple[str, float] | None = None

    def put(self, event: str) -> None:
        with self._lock:
            self._event = event, time.monotonic()

    def take(self) -> str | None:
        with self._lock:
            event, self._event = self._event, None
        return event[0] if event and time.monotonic() - event[1] < FRESH_S else None


class Events:
    def __init__(self, store: Store, tell: Callable[[str], None],
                 feel: Callable[[str], None] = lambda event: None):
        """`feel` hears of every event, and `tell` at most of one in `QUIET_S`."""
        self._store = store
        self._tell = tell
        self._feel = feel
        self._spoke: float | None = None
        self._tilt: Reading | None = None
        self._temperatures: deque[float] = deque(maxlen=COLD_READINGS)
        self._dropped = False

    def add(self, reading: Reading) -> None:
        if reading.value is None:
            return
        if reading.sensor == "tilt":
            before, self._tilt = self._tilt, reading
            if reading.value == 0 and before and before.value == 1 \
                    and reading.time - before.time <= MAX_AGE_S:
                self._happened("picked up")
        elif reading.sensor == "temperature":
            self._temperatures.append(reading.value)
            if len(self._temperatures) == COLD_READINGS:
                self._check_drop(reading.time)

    def _check_drop(self, now: float) -> None:
        end = now - TREND_S
        try:
            before = self._store.average("temperature", end - TREND_WINDOW_S, end)
        except sqlite3.Error as e:
            log.error("can't look up the older temperature: %s", e)
            return
        if before is None:
            return
        drop = before - max(self._temperatures)
        if drop >= DROP_C and not self._dropped:
            self._dropped = True
            self._happened("temperature drop")
        elif drop < REARM_C:
            self._dropped = False

    def _happened(self, event: str) -> None:
        self._feel(event)
        now = time.monotonic()
        if self._spoke is not None and now - self._spoke < QUIET_S:
            log.info("%s, but Rusty spoke less than %d minutes ago", event, QUIET_S // 60)
            return
        self._spoke = now
        log.info(event)
        self._tell(event)
