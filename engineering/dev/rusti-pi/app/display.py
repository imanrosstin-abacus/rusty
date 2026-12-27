"""Shows Rusty's face on the display.

The Linux driver offers the display as a file that holds the color of every pixel, such as /dev/fb0.
"""

from __future__ import annotations

import glob
import logging
import threading
import time
from collections.abc import Callable
from pathlib import Path

from .face import Face, Look, picture

log = logging.getLogger("rusty.display")

AWAKE_S = 10  # the voice program repeats it more often than this. If it dies, the background goes back
AGAIN_S = 30  # how often to look for a missing display
DRIVERS = "fb_"  # the names of the drivers for small displays start with this. Never draw on a monitor
SYSTEM = Path("/sys/class/graphics")


class Awake:
    """Whether the voice program is in a conversation. It forgets when it isn't told again."""

    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._until = 0.0
        self.thinking = False
        self.changed = threading.Event()

    def set(self, awake: bool, thinking: bool = False) -> None:
        self._until = self._clock() + AWAKE_S if awake else 0.0
        self.thinking = thinking
        self.changed.set()

    def __bool__(self) -> bool:
        return self._clock() < self._until


def find(pattern: str, system: Path = SYSTEM) -> tuple[Path, int, int] | None:
    """The display, its width and its height."""
    for file in sorted(glob.glob(pattern)):
        about = system / Path(file).name
        try:
            if not (about / "name").read_text().startswith(DRIVERS):
                continue
            if (about / "bits_per_pixel").read_text().strip() != "16":
                log.warning("%s does not have 16 bits a pixel, so it is not used", file)
                continue
            width, height = (int(n) for n in (about / "virtual_size").read_text().split(","))
        except (OSError, ValueError) as e:
            log.warning("can't read about %s: %s", file, e)
            continue
        return Path(file), width, height
    return None


class Display:
    """Draws in a thread of its own, so that a slow or missing display holds up nothing."""

    def __init__(self, pattern: str, awake: Awake, sleepy: Callable[[], bool] = lambda: False, system: Path = SYSTEM):
        self._pattern = pattern
        self._awake = awake
        self._sleepy = sleepy
        self._system = system
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="display", daemon=True)
        self.connected = False

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._awake.changed.set()
        self._thread.join(timeout=5)

    def _run(self) -> None:
        while not self._stop.is_set():
            found = find(self._pattern, self._system)
            if found is None:
                self._stop.wait(AGAIN_S)
                continue
            file, width, height = found
            log.info("display: %s, %d x %d", file, width, height)
            try:
                self._draw(file, width, height)
            except OSError as e:
                log.warning("the display failed: %s", e)
                self.connected = False
                self._stop.wait(AGAIN_S)

    def _draw(self, file: Path, width: int, height: int) -> None:
        face = Face()
        shown: Look | None = None
        rows: list[bytes] = [b""] * height
        with file.open("r+b", buffering=0) as display:
            while not self._stop.is_set():
                self._awake.changed.clear()
                look = face.look(time.monotonic(), bool(self._awake), self._awake.thinking, self._sleepy())
                if look != shown:
                    before, rows = rows, picture(width, height, look)
                    _write_changes(display, before, rows)
                    shown, self.connected = look, True
                self._awake.changed.wait(face.wait)


def _write_changes(display, before: list[bytes], rows: list[bytes]) -> None:
    """The driver sends only the rows that are written, and sending all of them takes 40 ms."""
    changed = [y for y, row in enumerate(rows) if row != before[y]]
    if changed:
        first, last = changed[0], changed[-1]
        display.seek(first * len(rows[0]))
        display.write(b"".join(rows[first:last + 1]))
