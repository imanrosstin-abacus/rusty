"""Rusty's face: what the eyes do, and the picture of it.

The background tells whether Rusty is awake. Everything else is drawn on top of it.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass

Color = tuple[int, int, int]

ASLEEP: Color = (0, 0, 40)  # only the wake word is listened for, on the Pi itself
AWAKE: Color = (0, 150, 60)  # what is said now goes to Groq
EYES: Color = (255, 255, 255)

FRAME_S = 1 / 15  # while something moves. Otherwise nothing is drawn
IDLE_S = 1.0  # how often to look whether it became dark and quiet
BLINK_S = 0.3
BLINK_EVERY_S = (3.0, 7.0)
LOOK_S = 1.6  # to the left and to the right once, while thinking
LOOK_X, LOOK_Y = 0.08, 0.1  # how far, as a part of the width and of the height
CLOSED = 0.07  # a closed eye is a thin line
EASE = 0.45  # a movement covers this part of what is left in each frame


@dataclass(frozen=True)
class Look:
    awake: bool = False
    open: float = 1.0
    x: float = 0.0
    y: float = 0.0


class Face:
    """Call `look` again after `wait` seconds, or as soon as something changes."""

    def __init__(self, chance: Callable[[float, float], float] = random.uniform):
        self._chance = chance
        self._open, self._x, self._y = 1.0, 0.0, 0.0
        self._blink: float | None = None  # when the next one starts
        self._thinking_since: float | None = None
        self.wait = 0.0

    def look(self, now: float, awake: bool, thinking: bool, sleepy: bool) -> Look:
        thinking = awake and thinking
        sleeping = sleepy and not awake
        if not thinking:
            self._thinking_since = None
        elif self._thinking_since is None:
            self._thinking_since = now
        x = LOOK_X * math.sin(2 * math.pi * (now - self._thinking_since) / LOOK_S) if thinking else 0.0
        y = -LOOK_Y if thinking else 0.0
        to_open = 0.0 if sleeping else 1.0
        self._open, self._x, self._y = _ease(self._open, to_open), _ease(self._x, x), _ease(self._y, y)

        if self._blink is None or sleeping or now >= self._blink + BLINK_S:
            self._blink = now + self._chance(*BLINK_EVERY_S)
        blinking = now >= self._blink
        shut = 1 - abs(1 - 2 * (now - self._blink) / BLINK_S) if blinking else 0.0

        moving = thinking or blinking or (self._open, self._x, self._y) != (to_open, x, y)
        self.wait = FRAME_S if moving else min(IDLE_S, self._blink - now)
        return Look(awake, round(self._open * (1 - shut), 2), round(self._x, 3), round(self._y, 3))


def _ease(value: float, target: float) -> float:
    left = target - value
    return target if abs(left) < 0.01 else value + left * EASE


def _pixel(color: Color) -> bytes:
    """5 bits of red, 6 of green and 5 of blue."""
    red, green, blue = color
    return ((red >> 3) << 11 | (green >> 2) << 5 | blue >> 3).to_bytes(2, "little")


def picture(width: int, height: int, look: Look) -> list[bytes]:
    """The rows from top to bottom."""
    empty = _pixel(AWAKE if look.awake else ASLEEP) * width
    rows = [empty] * height
    across, down = width / 10, height / 4 * max(look.open, CLOSED)  # from the middle of an eye to its edge
    middle_y = height * (0.5 + look.y)
    for y in range(max(0, int(middle_y - down)), min(height, int(middle_y + down) + 1)):
        part = 1 - ((y + 0.5 - middle_y) / down) ** 2
        if part <= 0:
            continue
        half = across * part ** 0.5
        row = bytearray(empty)
        for eye in (0.3, 0.7):
            middle_x = width * (eye + look.x)
            left, right = round(middle_x - half), round(middle_x + half)
            row[left * 2:right * 2] = _pixel(EYES) * (right - left)
        rows[y] = bytes(row)
    return rows
