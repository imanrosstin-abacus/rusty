"""Rusty's face: which picture of its eyes comes next.

The pictures are drawn in advance by ../eyes, because the Pi would be too slow for it. Here they are only chosen.
"""

from __future__ import annotations

import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

EYES = Path(__file__).parent / "eyes"

IDLE, LISTENING, THINKING, SLEEPING, GLANCE = "idle", "listening", "thinking", "sleeping", "glance"
SUDDEN = ("flying", "interrupted")  # no blink before these
BLINKING = (IDLE, LISTENING)
BLINK_EVERY_S = (2.5, 6.0)
GLANCE_CHANCE = 0.25  # instead of a blink, while nothing happens
IDLE_S = 1.0  # how often to look whether it became dark and quiet


@dataclass(frozen=True)
class Clip:
    """One expression."""

    width: int
    height: int
    fps: float
    once: bool
    frames: tuple[bytes, ...]  # packed
    closing: tuple[bytes, ...]  # the same eyes, from half closed to closed


def load(folder: Path = EYES) -> dict[str, Clip]:
    """All expressions by name. They take about 3 MB. Raises OSError without them."""
    clips = {}
    for file in sorted(folder.glob("*.eyes")):
        head, data = file.read_bytes().split(b"\n", 1)
        about, frames = json.loads(head), []
        for size in about["sizes"]:
            frames.append(data[:size])
            data = data[size:]
        open_ones = len(frames) - about["closing"]
        clips[file.stem] = Clip(about["width"], about["height"], about["fps"], about["once"],
                                tuple(frames[:open_ones]), tuple(frames[open_ones:]))
    if IDLE not in clips:
        raise OSError(f"no eyes in {folder}. Run python eyes/build.py")
    return clips


class Face:
    """Call `next` again after `wait` seconds, or as soon as something changes."""

    def __init__(self, clips: dict[str, Clip], chance: Callable[[float, float], float] = random.uniform):
        self._clips = clips
        self._chance = chance
        self.name = IDLE
        self._since: float | None = None  # when this expression started
        self._between: list[bytes] = []  # frames of a blink, which come first
        self._blink = 0.0
        self.wait = 0.0

    def next(self, now: float, wanted: str) -> bytes:
        """The packed picture for this moment."""
        if wanted not in self._clips:
            wanted = IDLE
        if self._since is None:
            self._begin(IDLE, now)
        clip = self._clips[self.name]
        over = clip.once and now - self._since >= len(clip.frames) / clip.fps
        if self.name == GLANCE and wanted == IDLE and not over:
            wanted = GLANCE
        if wanted != self.name:
            self._change(wanted, now)
        elif not self._between and self.name in BLINKING and now >= self._blink:
            if self.name == IDLE and GLANCE in self._clips and self._chance(0, 1) < GLANCE_CHANCE:
                self._begin(GLANCE, now)
            else:
                self._between = [*clip.closing, *reversed(clip.closing[:-1])]
                self._plan_blink(now)

        clip = self._clips[self.name]
        self.wait = 1 / clip.fps
        if self._between:
            self._since = now + 1 / clip.fps  # the expression starts after it
            return self._between.pop(0)
        frame = max(0, int((now - self._since) * clip.fps + 0.01))
        if clip.once:
            frame = min(frame, len(clip.frames) - 1)
        elif len(clip.frames) == 1:
            self.wait = max(0.01, min(IDLE_S, self._blink - now if self.name in BLINKING else IDLE_S))
        return clip.frames[frame % len(clip.frames)]

    def _change(self, name: str, now: float) -> None:
        before, after = self._clips[self.name], self._clips[name]
        glancing = GLANCE in (self.name, name) and IDLE in (self.name, name)  # these two fit together
        self._begin(name, now)
        if name not in SUDDEN and not glancing:
            self._between = [*before.closing, *reversed(after.closing[:-1])]

    def _begin(self, name: str, now: float) -> None:
        self.name, self._since, self._between = name, now, []
        self._plan_blink(now)

    def _plan_blink(self, now: float) -> None:
        self._blink = now + self._chance(*BLINK_EVERY_S)
