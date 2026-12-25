"""Notices when something happens, and chooses a fixed sentence for it."""

from __future__ import annotations

import logging
import random
import sqlite3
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

SENTENCES = {
    "picked up": ["Whoa, I'm flying!", "Hey, where are we going?", "Careful, I'm fragile!"],
    "temperature drop": ["Brr, it's getting cold in here.", "Did someone open a window?"],
}


def say(sentence: str) -> None:
    """The only way out for sentences. Phase 2 sends them to the speaker instead."""
    log.info("SAY: %s", sentence)


class Events:
    def __init__(self, store: Store, say: Callable[[str], None] = say):
        self._store = store
        self._say = say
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
        now = time.monotonic()
        if self._spoke is not None and now - self._spoke < QUIET_S:
            log.info("%s, but Rusty spoke less than %d minutes ago", event, QUIET_S // 60)
            return
        self._spoke = now
        log.info(event)
        self._say(random.choice(SENTENCES[event]))
