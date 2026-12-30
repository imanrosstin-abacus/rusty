"""How full the battery is, and which of three modes Rusty is in: operational, low or charging.

The battery module has a chip, an INA219, that measures the battery's voltage and the current into or out of it.
"""

from __future__ import annotations

import fcntl
import logging
import os
import threading
import time
from collections import deque
from collections.abc import Callable
from contextlib import suppress

log = logging.getLogger("rusty.battery")

UNKNOWN = "unknown"  # no battery module was ever found, such as at the desk. Rusty then does everything as usual
OPERATIONAL, LOW, CHARGING = "operational", "low battery", "charging"
SIMULATED = {OPERATIONAL: (11.4, -0.8), LOW: (10.0, -0.8), CHARGING: (11.8, 1.5)}  # volts and amperes

LOW_PCT = 20
ENOUGH_PCT = 30  # after it was low. Without this gap, the mode would jump back and forth
CHARGER_A = -0.12  # on battery, the Pi alone takes much more. So above this, the charger is in, even if the battery is full
READ_S = 2
SURE = 3  # so many readings in a row, before Rusty believes that the charger was plugged in or out
READINGS = 30  # one minute. The voltage drops for a moment when the motors start, and that is not a low battery
LOST_S = 60  # without a reading, the level is unknown

# Volts of the whole battery, and how full it is then. Estimated for 3 cells with a small load, not measured yet
LEVELS = ((9.0, 0), (9.9, 8), (10.35, 20), (10.65, 35), (10.95, 50), (11.4, 68), (11.85, 84), (12.3, 97), (12.45, 100))


def percent(volts: float) -> int:
    for (v0, p0), (v1, p1) in zip(LEVELS, LEVELS[1:]):
        if volts <= v1:
            return max(0, round(p0 + (p1 - p0) * (volts - v0) / (v1 - v0)))
    return 100


class Ina219:
    """Reads the chip through a file such as /dev/i2c-1. Raises OSError when it is not there."""

    ADDRESSES = (0x41, 0x40)
    SETTINGS = 0x3FFF  # up to 32 V, and each value is the average of 128 measurements, which takes 68 ms
    SHUNT_OHM = 0.01  # the current flows through this resistor, and the chip measures the voltage across it
    USE_ADDRESS = 0x0703  # from linux/i2c-dev.h

    def __init__(self, bus: str):
        self._bus = bus
        self._file: int | None = None

    def read(self) -> tuple[float, float]:
        """Volts, and amperes: positive into the battery, negative out of it."""
        try:
            if self._file is None:
                self._open()
            shunt = int.from_bytes(self._get(1), "big", signed=True) * 0.00001
            volts = (int.from_bytes(self._get(2), "big") >> 3) * 0.004
        except OSError:
            self.close()
            raise
        return volts, shunt / self.SHUNT_OHM

    def _open(self) -> None:
        self._file = os.open(self._bus, os.O_RDWR | os.O_CLOEXEC)
        for address in self.ADDRESSES:
            with suppress(OSError):
                fcntl.ioctl(self._file, self.USE_ADDRESS, address)
                os.write(self._file, bytes((0, *self.SETTINGS.to_bytes(2, "big"))))
                if int.from_bytes(self._get(0), "big") == self.SETTINGS:
                    time.sleep(0.2)  # until the first values with these settings are there
                    log.info("battery module found at 0x%x", address)
                    return
        raise OSError(f"no battery module on {self._bus}")

    def _get(self, register: int) -> bytes:
        os.write(self._file, bytes((register,)))
        data = os.read(self._file, 2)
        if len(data) != 2:
            raise OSError("the battery module gave half an answer")
        return data

    def close(self) -> None:
        if self._file is not None:
            os.close(self._file)
            self._file = None


class Battery:
    """`read` returns volts and amperes, or raises OSError. Without it, the mode stays unknown."""

    def __init__(self, read: Callable[[], tuple[float, float]] | None, clock: Callable[[], float] = time.monotonic):
        self._read = read
        self._clock = clock
        self._volts: deque[float] = deque(maxlen=READINGS)
        self._charger: deque[bool] = deque(maxlen=SURE)
        self._amperes = 0.0
        self._read_at: float | None = None
        self._failing = False
        self._was_low = False
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="battery", daemon=True)
        self.mode = UNKNOWN

    def start(self) -> None:
        if self._read:
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._read:
            self._thread.join(timeout=5)

    @property
    def connected(self) -> bool:
        return self._read_at is not None and self._clock() - self._read_at < LOST_S

    def low(self) -> bool:
        return self.mode == LOW

    def hindrance(self) -> str | None:
        """Why Rusty must not move: LOW, or CHARGING because of the cable. None when it may."""
        return self.mode if self.mode in (LOW, CHARGING) else None

    def summary(self) -> dict:
        if not self.connected:
            return {"mode": self.mode, "percent": None, "volts": None, "amperes": None}
        volts = sum(self._volts) / len(self._volts)
        return {"mode": self.mode, "percent": percent(volts), "volts": round(volts, 2), "amperes": round(self._amperes, 2)}

    def step(self) -> None:
        """Reads once. If that fails, the mode stays as it was: a loose wire must not make a low battery look fine."""
        try:
            volts, self._amperes = self._read()
        except OSError as e:
            if not self._failing:
                log.warning("can't read the battery: %s", e)
            self._failing = True
            return
        self._failing, self._read_at = False, self._clock()
        self._volts.append(volts)
        self._charger.append(self._amperes > CHARGER_A)
        mode = self._judge()
        if mode != self.mode:
            log.info("%s, was %s: %.2f V, %.2f A", mode, self.mode, volts, self._amperes)
            self.mode = mode

    def _judge(self) -> str:
        if len(self._charger) < SURE or len(set(self._charger)) > 1:
            return self.mode
        if self._charger[0]:
            self._was_low = self._was_low or self.mode == LOW
            return CHARGING
        if self.mode == CHARGING:  # charging raises the voltage, so what was measured until now doesn't count
            while len(self._volts) > SURE:
                self._volts.popleft()
        level = percent(sum(self._volts) / len(self._volts))
        if self.mode == LOW:  # only the charger ends it. Without a load the voltage rises again, but not the charge
            return LOW
        if self._was_low and level < ENOUGH_PCT:
            return LOW
        self._was_low = False
        return LOW if level <= LOW_PCT and len(self._volts) == READINGS else OPERATIONAL

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.step()
            except Exception:  # nothing may end this thread
                log.exception("the battery's mode is not updated")
            self._stop.wait(READ_S if not self._failing else 5 * READ_S)
