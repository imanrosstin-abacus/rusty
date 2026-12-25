"""A pretend ESP32, for developing without the board. It sends the same lines as the real one."""

from __future__ import annotations

import json
import math
import time
from collections import deque


class SimulatedPort:
    def __init__(self):
        self._started = time.monotonic()
        self._next = 0.0
        self._motion: int | None = None
        self._lines: deque[bytes] = deque()
        self._send(type="start", firmware="simulated")

    def readline(self, size: int = -1, /) -> bytes:
        if not self._lines:
            time.sleep(1)
            self._tick(time.monotonic() - self._started)
        return self._lines.popleft() if self._lines else b""

    def close(self) -> None:
        pass

    def _send(self, **message) -> None:
        self._lines.append(json.dumps(message, separators=(",", ":")).encode() + b"\r\n")

    def _reading(self, sensor: str, value: int | None, unit: str, **extra) -> None:
        self._send(type="reading", sensor=sensor, value=value, unit=unit, **extra)

    def _send_motion(self) -> None:
        extra = {"error": "warming up"} if self._motion is None else {}
        self._reading("motion", self._motion, "bool", **extra)

    def _tick(self, t: float) -> None:
        """t: seconds since the start. Someone moves for 2 seconds in every 45."""
        motion = None if t < 60 else int(t % 45 < 2)
        if motion != self._motion:
            self._motion = motion
            self._send_motion()
        if t < self._next:
            return
        self._next += 10
        self._send(type="heartbeat", uptime_ms=int(t * 1000))
        self._reading("temperature", round(21 + 3 * math.sin(t / 600)), "C")
        self._reading("humidity", round(40 + 5 * math.sin(t / 900)), "%")
        self._reading("light", 300 if t % 600 < 300 else 3500, "raw")  # 5 minutes bright, then dark
        self._reading("tilt", int(t % 300 < 280), "bool")  # tipped for 20 seconds
        self._send_motion()
