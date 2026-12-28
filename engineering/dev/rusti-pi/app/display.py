"""Shows Rusty's face on the display.

The Linux driver offers the display as a file that holds the color of every pixel, such as /dev/fb0.
"""

from __future__ import annotations

import glob
import logging
import threading
import time
import zlib
from collections.abc import Callable
from pathlib import Path

from .face import IDLE, LISTENING, SLEEPING, Face, load

log = logging.getLogger("rusty.display")

AWAKE_S = 10  # the voice program repeats it more often than this. If it dies, the eyes go back
AGAIN_S = 30  # how often to look for a missing display
DRIVERS = "fb_"  # the names of the drivers for small displays start with this. Never draw on a monitor
SYSTEM = Path("/sys/class/graphics")


REACTIONS = {"flying": 5.0, "cold": 8.0, "interrupted": 1.6}  # how long they are shown, whatever else happens


class Feelings:
    """What the eyes should show: a short reaction, or what the voice program does. It forgets when it isn't told again."""

    def __init__(self, sleepy: Callable[[], bool] = lambda: False, clock: Callable[[], float] = time.monotonic):
        self._sleepy = sleepy
        self._clock = clock
        self._talking = IDLE
        self._until = 0.0
        self._reaction = IDLE
        self._reaction_until = 0.0
        self.changed = threading.Event()

    def talk(self, awake: bool, face: str = LISTENING) -> None:
        """From the voice program."""
        if awake and face in REACTIONS:
            self.react(face)
            face = LISTENING
        self._talking = face
        self._until = self._clock() + AWAKE_S if awake else 0.0
        self.changed.set()

    def react(self, face: str) -> None:
        self._reaction, self._reaction_until = face, self._clock() + REACTIONS[face]
        self.changed.set()

    def now(self) -> str:
        now = self._clock()
        if now < self._reaction_until:
            return self._reaction
        if now < self._until:
            return self._talking
        return SLEEPING if self._sleepy() else IDLE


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

    def __init__(self, pattern: str, feelings: Feelings, system: Path = SYSTEM):
        self._pattern = pattern
        self._feelings = feelings
        self._system = system
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="display", daemon=True)
        self.connected = False

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._feelings.changed.set()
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
        clips = load()
        sizes = {(clip.width, clip.height) for clip in clips.values()}
        if sizes != {(width, height)}:
            raise OSError(f"the eyes are drawn for {sizes}")
        face = Face(clips)
        shown = b""
        with file.open("r+b", buffering=0) as display:
            while not self._stop.is_set():
                started = time.monotonic()
                self._feelings.changed.clear()
                picture = face.next(started, self._feelings.now())
                if picture != shown:
                    display.seek(0)
                    display.write(zlib.decompress(picture))  # the driver always sends all of it, which takes 80 ms
                    shown, self.connected = picture, True
                # A change may cut a pause short, but not a movement
                pause = face.wait - (time.monotonic() - started)
                if pause > 0:
                    (self._feelings.changed if face.wait > 0.1 else self._stop).wait(pause)
