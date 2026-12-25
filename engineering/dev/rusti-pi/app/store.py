"""Keeps the readings in SQLite. They are written in one batch a minute, to spare the SD card."""

from __future__ import annotations

import logging
import sqlite3
import threading
from collections import deque
from contextlib import closing
from pathlib import Path

from .sensors import Reading

log = logging.getLogger("rusty.store")

WRITE_EVERY_S = 60
MAX_WAITING = 50_000  # about a day of readings, in case the database can't be written

SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (
    time REAL NOT NULL,    -- seconds since 1970
    sensor TEXT NOT NULL,
    value NUMERIC,         -- NULL: the sensor failed, and error says why
    error TEXT
);
CREATE INDEX IF NOT EXISTS readings_by_sensor ON readings (sensor, time);
"""


class Store:
    def __init__(self, path: Path):
        self.path = path
        self.working = False  # whether the last write succeeded
        self._waiting: deque[Reading] = deque(maxlen=MAX_WAITING)  # drops the oldest when full
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="store", daemon=True)

    def start(self) -> None:
        self.write()  # creates the database, and shows at once whether it can be written
        self._thread.start()

    def stop(self) -> None:
        """Writes what is left. Stop the sensor reader first."""
        self._stop.set()
        self._thread.join(timeout=10)

    def add(self, reading: Reading) -> None:
        self._waiting.append(reading)

    def _run(self) -> None:
        while not self._stop.wait(WRITE_EVERY_S):
            self.write()
        self.write()

    def write(self) -> None:
        """Never raises: after a failure, the readings wait for the next attempt."""
        batch = []
        while self._waiting:
            batch.append(self._waiting.popleft())
        try:
            with closing(sqlite3.connect(self.path)) as db:
                db.executescript(SCHEMA)
                with db:  # one transaction
                    db.executemany(
                        "INSERT INTO readings VALUES (?, ?, ?, ?)",
                        [(r.time, r.sensor, r.value, r.error) for r in batch],
                    )
        except (sqlite3.Error, OSError) as e:
            free = MAX_WAITING - len(self._waiting)
            self._waiting.extendleft(reversed(batch[-free:] if free > 0 else []))
            log.error("can't write %s, %d readings wait: %s", self.path, len(self._waiting), e)
            self.working = False
        else:
            self.working = True
            log.debug("wrote %d readings", len(batch))

    def read(self, sensor: str, since: float, limit: int) -> list[tuple]:
        """Returns (time, value, error), oldest first. Raises sqlite3.Error."""
        return self._query(
            "SELECT time, value, error FROM readings"
            " WHERE sensor = ? AND time >= ? ORDER BY time LIMIT ?",
            sensor, since, limit,
        )

    def average(self, sensor: str, start: float, end: float) -> float | None:
        """Leaves out failed readings. None if there is nothing. Raises sqlite3.Error."""
        return self._query(
            "SELECT avg(value) FROM readings WHERE sensor = ? AND time BETWEEN ? AND ?",
            sensor, start, end,
        )[0][0]

    def last_time(self, sensor: str, value: float) -> float | None:
        """When the sensor last had this value. Raises sqlite3.Error."""
        rows = self._query(
            "SELECT time FROM readings WHERE sensor = ? AND value = ? ORDER BY time DESC LIMIT 1",
            sensor, value,
        )
        return rows[0][0] if rows else None

    def _query(self, sql: str, *values) -> list[tuple]:
        with closing(sqlite3.connect(f"{self.path.absolute().as_uri()}?mode=ro", uri=True)) as db:
            return db.execute(sql, values).fetchall()
