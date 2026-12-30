"""Decides whether Rusty's wheels turn, and who may turn them. Everything that drives goes through `Wheels`.

The ESP32 stops by itself 200 ms after the last command, so while Rusty drives, the command is sent again and again.
"""

from __future__ import annotations

import hmac
import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

log = logging.getLogger("rusty.drive")

FRESH_S = 0.3  # a command counts this long. Whoever drives repeats it 10 times a second
SEND_S = 0.05  # well below the 200 ms of the ESP32, so that one late command doesn't make Rusty stutter
SETTLE_S = 0.5  # "stand still" is repeated this long
TURN_S = 3  # after someone's last movement, for this long nobody else can drive

# What one spoken command does: the speeds of the left and the right wheel, and the seconds. Calculated for 0.22 m/s
# at full speed, and to be measured on the real Rusty: about 20 cm, or a quarter turn
MOVES = {
    "move_forward": (60, 60, 1.5),
    "move_back": (-60, -60, 1.5),
    "turn_left": (-60, 60, 0.9),
    "turn_right": (60, -60, 0.9),
}

MIN_PIN = 6  # digits
TRIES = 5  # wrong PINs from one address, then it has to wait
LOCKED_S = 60


@dataclass(eq=False)
class Driver:
    """Someone who may drive: an open control page, or the voice."""

    stops_seen: int = -1  # when it last let go of the buttons. -1: not yet


class Wheels:
    """`send` gets the speeds of the left and the right wheel in percent, and returns whether the ESP32 got them.
    `hindrance` says why Rusty must not move now, such as "low battery", or None."""

    def __init__(self, send: Callable[[int, int], bool], clock: Callable[[], float] = time.monotonic,
                 hindrance: Callable[[], str | None] = lambda: None):
        self._send = send
        self._clock = clock
        self._hindrance = hindrance
        self._lock = threading.Lock()
        self._changed = threading.Event()
        self._ending = False
        self._speeds = (0, 0)
        self._until = 0.0  # when the speeds are too old
        self._driver: Driver | None = None
        self._moved = 0.0  # when the driver last wanted to move
        self._stops = 0  # how often someone pressed stop
        self._settled = 0.0
        self._thread = threading.Thread(target=self._run, name="wheels", daemon=True)

    def start(self) -> None:
        self._thread.start()

    def end(self) -> None:
        self.stop()
        self._ending = True
        self._changed.set()
        self._thread.join(timeout=5)
        self._send(0, 0)

    def drive(self, who: Driver, left: int, right: int, seconds: float = FRESH_S) -> str:
        """For so many seconds, unless a new command comes. Returns "ok", "busy" when someone else drives, "stopped" until `who` lets go after a stop, or the hindrance."""
        with self._lock:
            if reason := self._hindrance():
                who.stops_seen = -1  # a button that is still held must not start Rusty when the hindrance is over
                self._driver = None
                self._set(0, 0)
                return reason
            now = self._clock()
            mine = self._driver is who
            if not mine and self._driver and now - self._moved < TURN_S:
                if not left and not right:
                    who.stops_seen = self._stops
                return "busy"
            if not left and not right:
                who.stops_seen = self._stops
                if mine:
                    self._set(0, 0)
                return "ok"
            if who.stops_seen != self._stops:
                return "stopped"
            self._driver, self._moved = who, now + seconds - FRESH_S
            self._until = now + seconds
            self._set(left, right)
            return "ok"

    def move(self, who: Driver, name: str) -> str:
        """One of MOVES. It ends by itself. Returns the same as `drive`."""
        self.drive(who, 0, 0)  # every spoken command is a new wish, so it counts as having let go
        return self.drive(who, *MOVES[name])

    def stop(self) -> None:
        """Always works, for everyone. Whoever drives must let go first, before Rusty moves again."""
        with self._lock:
            self._stops += 1
            self._driver = None
            self._set(0, 0)

    def leave(self, who: Driver) -> None:
        """`who` is gone, for example because the page was closed."""
        with self._lock:
            if self._driver is who:
                self._driver = None
                self._set(0, 0)

    def _set(self, left: int, right: int) -> None:
        if (left, right) != self._speeds:
            self._speeds = left, right
            self._changed.set()
        if not left and not right:
            self._settled = max(self._settled, self._clock() + SETTLE_S)

    def step(self) -> bool:
        """Sends what the wheels must do now. False when there is nothing more to say."""
        with self._lock:
            now = self._clock()
            if self._speeds != (0, 0) and now >= self._until:
                log.info("the last command is over, so Rusty stops")
                self._set(0, 0)
            if self._speeds != (0, 0) and (reason := self._hindrance()):
                log.info("Rusty stops: %s", reason)
                self._driver = None
                self._stops += 1
                self._set(0, 0)
            speeds = self._speeds
            if speeds == (0, 0) and now >= self._settled:
                return False
        if not self._send(*speeds) and speeds != (0, 0):
            log.warning("the ESP32 does not listen, so Rusty stops")
            self.stop()  # it must not drive on by itself when the ESP32 is back
        return True

    def _run(self) -> None:
        while not self._ending:
            self._changed.clear()
            try:
                active = self.step()
            except Exception:  # nothing may end this thread
                log.exception("driving failed")
                active = True
            self._changed.wait(SEND_S if active else None)


class Pin:
    """Checks the PIN. After too many wrong ones, an address has to wait."""

    def __init__(self, pin: str, clock: Callable[[], float] = time.monotonic):
        if pin and not (pin.isascii() and pin.isdigit() and len(pin) >= MIN_PIN):
            log.error("DRIVE_PIN must have %d digits or more, so nobody can drive", MIN_PIN)
            pin = ""
        self._pin = pin
        self._clock = clock
        self._wrong: dict[str, tuple[int, float]] = {}  # address: how often, and since when

    def check(self, pin: str, address: str) -> str:
        """Returns "ok", "wrong pin", "wait", or "no pin" when none is set. Then nobody can drive."""
        if not self._pin:
            return "no pin"
        now = self._clock()
        self._wrong = {a: (n, t) for a, (n, t) in self._wrong.items() if now - t < LOCKED_S}
        count, _ = self._wrong.get(address, (0, now))
        if count >= TRIES:
            return "wait"
        if hmac.compare_digest(pin.encode(), self._pin.encode()):
            self._wrong.pop(address, None)
            return "ok"
        self._wrong[address] = count + 1, now
        log.warning("wrong PIN from %s", address)
        return "wrong pin"
