"""Asks rusty-pi to move Rusty, one short movement for each spoken command, and to stop."""

from __future__ import annotations

import logging
import threading
import time
from pathlib import Path

import httpx

from . import fixed
from .groq import KEY_FILE, read_setting
from .senses import URL

log = logging.getLogger("rusty.drive")

PIN_FILE = KEY_FILE.with_name("drive.env")  # engineering/deploy/set-drive-pin.sh writes it

# What Rusty says when it moves. How far it goes is decided in rusti-pi/app/drive.py
MOVES = {
    "move_forward": fixed.FORWARD,
    "move_back": fixed.BACK,
    "turn_left": fixed.LEFT,
    "turn_right": fixed.RIGHT,
}
# Rusty can't do these. They are on the list so that the model doesn't choose "move_forward" for them
IMPOSSIBLE = {"come_closer": fixed.CANT_COME, "go_to_place": fixed.CANT_FIND}
COMMANDS = ("stop", *MOVES, *IMPOSSIBLE)  # the only ones that exist
REFUSED = {"no pin": fixed.CANT_DRIVE, "busy": fixed.BUSY, "stopped": fixed.STANDING}  # otherwise NO_WHEELS
TRIES = 3


class Drive:
    def __init__(self, url: str = URL, transport: httpx.BaseTransport | None = None, pin_file: Path = PIN_FILE):
        self._http = httpx.Client(base_url=url, timeout=1, transport=transport)
        self._pin_file = pin_file
        self._ends = 0.0

    def carry_out(self, name: str) -> str:
        """Does one of COMMANDS, and returns what Rusty says about it. Never raises."""
        if name in IMPOSSIBLE:
            return IMPOSSIBLE[name]
        if name == "stop":
            return fixed.STANDING if self._stop() else fixed.NO_WHEELS
        try:
            # Read every time, so that a new PIN works at once
            pin = read_setting("DRIVE_PIN", self._pin_file)
            response = self._http.post("/drive/move", json={"name": name, "pin": pin})
            response.raise_for_status()
            answer = response.json()
            state, seconds = answer["state"], float(answer["seconds"])
        except (httpx.HTTPError, OSError, ValueError, KeyError, TypeError) as e:
            log.warning("can't move: %s", type(e).__name__)
            self.stop()  # the command may have arrived, and only its answer was lost
            return fixed.NO_WHEELS
        log.info("%s: %s", name, state)
        if state != "ok":
            return REFUSED.get(state, fixed.NO_WHEELS)
        self._ends = time.monotonic() + seconds
        return MOVES[name]

    def remaining(self) -> float:
        """Seconds until the movement is over."""
        return max(0.0, self._ends - time.monotonic())

    def stop(self) -> None:
        """Stops the wheels, whoever drives. It returns at once, so that Rusty goes on listening."""
        self._ends = 0.0
        threading.Thread(target=self._stop, name="stop", daemon=True).start()

    def _stop(self) -> bool:
        self._ends = 0.0
        for _ in range(TRIES):
            try:
                self._http.post("/drive/stop").raise_for_status()
                return True
            except httpx.HTTPError as e:
                log.warning("can't stop the wheels: %s", type(e).__name__)
        return False
