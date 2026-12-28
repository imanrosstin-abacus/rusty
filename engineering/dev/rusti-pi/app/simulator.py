"""A pretend ESP32, for developing without the board. It sends the same lines as the real one."""

from __future__ import annotations

import json
import math
import re
import threading
import time
from collections import deque


STOP_S = 0.2  # without a new command, like the real one
COMMAND = re.compile(rb'\{"type":"drive","left":(-?\d+),"right":(-?\d+)\}\n')


class SimulatedPort:
    def __init__(self):
        self._started = time.monotonic()
        self._next = 0.0
        self._motion: int | None = None
        self._lines: deque[bytes] = deque()
        self._speeds: tuple[int, int] = (0, 0)
        self._until: float | None = None  # when the wheels stop without a new command
        self._ticked = self._started
        self._woken = threading.Event()  # a command came, on another thread
        self._send(type="start", firmware="simulated")
        self._send(type="drive", left=0, right=0, stopped="start")

    def readline(self, size: int = -1, /) -> bytes:
        if not self._lines:
            now, until = time.monotonic(), self._until
            self._woken.wait(max(0, min(self._ticked + 1, until or math.inf) - now))
            self._woken.clear()
            now, until = time.monotonic(), self._until
            if until and now >= until:
                self._stop("no command")
            if now - self._ticked >= 1:
                self._ticked = now
                self._tick(now - self._started)
        return self._lines.popleft() if self._lines else b""

    def write(self, data: bytes, /) -> None:
        command = COMMAND.fullmatch(data)
        speeds = (int(command[1]), int(command[2])) if command else (999, 999)
        if max(map(abs, speeds)) > 100:
            self._stop("broken line")
        else:
            is_new = self._until is None or speeds != self._speeds
            self._speeds, self._until = speeds, time.monotonic() + STOP_S
            if is_new:
                self._send(type="drive", left=speeds[0], right=speeds[1])
        self._woken.set()

    def _stop(self, why: str) -> None:
        if self._until is not None:
            self._send(type="drive", left=0, right=0, stopped=why)
        self._speeds, self._until = (0, 0), None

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
