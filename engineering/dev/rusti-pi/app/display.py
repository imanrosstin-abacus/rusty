"""Draws Rusty's display. The background tells whether Rusty is awake, and everything else is drawn on top of it.

The Linux driver offers the display as a file that holds the color of every pixel, such as /dev/fb0.
"""

from __future__ import annotations

import glob
import logging
import threading
import time
from collections.abc import Callable
from pathlib import Path

log = logging.getLogger("rusty.display")

Color = tuple[int, int, int]

ASLEEP: Color = (0, 0, 40)  # only the wake word is listened for, on the Pi itself
AWAKE: Color = (0, 150, 60)  # what is said now goes to Groq
EYES: Color = (255, 255, 255)

AWAKE_S = 10  # the voice program repeats it more often than this. If it dies, the background goes back
AGAIN_S = 30  # how often to look for a missing display
DRIVERS = "fb_"  # the names of the drivers for small displays start with this. Never draw on a monitor
SYSTEM = Path("/sys/class/graphics")


class Awake:
    """Whether the voice program is in a conversation. It forgets when it isn't told again."""

    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._until = 0.0
        self.changed = threading.Event()

    def set(self, awake: bool) -> None:
        self._until = self._clock() + AWAKE_S if awake else 0.0
        self.changed.set()

    def __bool__(self) -> bool:
        return self._clock() < self._until


def _pixel(color: Color) -> bytes:
    """5 bits of red, 6 of green and 5 of blue."""
    red, green, blue = color
    return ((red >> 3) << 11 | (green >> 2) << 5 | blue >> 3).to_bytes(2, "little")


def picture(width: int, height: int, awake: bool) -> bytes:
    rows = [bytearray(_pixel(AWAKE if awake else ASLEEP) * width) for _ in range(height)]
    _draw_eyes(rows, width, height)
    return b"".join(rows)


def _draw_eyes(rows: list[bytearray], width: int, height: int) -> None:
    across, down = width / 10, height / 4  # from the middle of an eye to its edge
    for y, row in enumerate(rows):
        part = 1 - ((y + 0.5 - height / 2) / down) ** 2
        if part <= 0:
            continue
        half = across * part ** 0.5
        for middle in (width * 0.3, width * 0.7):
            left, right = round(middle - half), round(middle + half)
            row[left * 2:right * 2] = _pixel(EYES) * (right - left)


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

    def __init__(self, pattern: str, awake: Awake, system: Path = SYSTEM):
        self._pattern = pattern
        self._awake = awake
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
        shown = None
        while not self._stop.is_set():
            self._awake.changed.clear()
            awake = bool(self._awake)
            if awake != shown:
                with file.open("r+b", buffering=0) as display:
                    display.write(picture(width, height, awake))
                shown, self.connected = awake, True
            self._awake.changed.wait(1)  # the end of AWAKE_S sets no event
