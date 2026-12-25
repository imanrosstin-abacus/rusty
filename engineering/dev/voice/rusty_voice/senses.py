"""Asks rusty-pi what Rusty senses, now and in the last day."""

from __future__ import annotations

import logging
import os
import time
from datetime import datetime

import httpx

log = logging.getLogger("rusty.senses")

URL = os.getenv("RUSTY_URL", "http://127.0.0.1:8000")
MAX_HOURS = 24
PARTS = 12  # a history is summed up in this many parts, because a small model reads long lists badly


class Senses:
    def __init__(self, url: str = URL, transport: httpx.BaseTransport | None = None):
        self._http = httpx.Client(base_url=url, timeout=3, transport=transport)

    def now(self) -> dict:
        """The summary of the surroundings. Never raises."""
        try:
            response = self._http.get("/surroundings")
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as e:
            log.warning("rusty-pi does not answer: %s", e)
            return {"problem": "All sensors are unreachable right now, so every value is unknown."}

    def history(self, sensor: str, hours: float) -> dict:
        """Lowest, highest and average, for the whole time and for each part. Never raises."""
        end = time.time()
        start = end - min(max(hours, 0.1), MAX_HOURS) * 3600
        try:
            readings, unit = self._readings(sensor, start)
        except (httpx.HTTPError, ValueError, KeyError) as e:
            log.warning("no history of %s: %s", sensor, e)
            return {"problem": f"The history of {sensor} is not available."}
        if not readings:
            return {"problem": f"No readings of {sensor} are stored for this time."}
        length = (end - start) / PARTS
        parts: dict[int, list] = {}
        for t, value in readings:
            parts.setdefault(min(int((t - start) / length), PARTS - 1), []).append(value)
        stored_s = end - readings[0][0]
        short = stored_s < end - start - max(length, 120)  # less than what was asked for
        return {
            "sensor": sensor, "unit": unit,
            **({"note": f"Only the last {_duration(stored_s)} are stored."} if short else {}),
            "first_reading": _clock(readings[0][0]),
            **_summary([v for _, v in readings]),
            "parts": [{"from": _clock(start + i * length), **_summary(values)}
                      for i, values in sorted(parts.items())],
        }

    def _readings(self, sensor: str, start: float) -> tuple[list[tuple[float, float]], str]:
        found: list[tuple[float, float]] = []
        while True:
            response = self._http.get(
                "/readings", params={"sensor": sensor, "since": start, "limit": 10_000})
            response.raise_for_status()
            page = response.json()
            rows = [(datetime.fromisoformat(r["time"]).timestamp(), r["value"])
                    for r in page["readings"]]
            found += [(t, v) for t, v in rows if v is not None]
            if not page["more"] or not rows:
                return found, page["unit"]
            start = rows[-1][0] + 0.001


def _clock(t: float) -> str:
    return time.strftime("%a %H:%M", time.localtime(t))


def _duration(seconds: float) -> str:
    minutes = max(1, round(seconds / 60))
    return f"{minutes} minutes" if minutes < 120 else f"{round(minutes / 60)} hours"


def _summary(values: list) -> dict:
    return {"lowest": min(values), "highest": max(values),
            "average": round(sum(values) / len(values), 1)}
