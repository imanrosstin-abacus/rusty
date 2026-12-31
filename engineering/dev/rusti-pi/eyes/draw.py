"""Draws Rusty's eyes. `EXPRESSIONS` at the end says what each one does; everything above only draws it.

They are as simple as those on the 3D models: one flat shape for each eye, a straight cut as the lid, and a pupil. The
usual eyes have the measures of design/mechanical/bodies/horned/project/eyes.part.txt.

It runs on the development machine, because it needs Pillow and takes a while. `build.py` saves the frames for the Pi.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, replace

from PIL import Image, ImageDraw

WIDTH, HEIGHT = 320, 240
FPS = 15
LARGE = 3  # drawn this much larger, and then made smaller, for smooth edges
MM = WIDTH / 48.96  # pixels in a millimetre of the 2.4-inch display
BLACK = (0, 0, 0)
AMBER, GREEN, RED, BLUE = (255, 181, 46), (40, 224, 104), (255, 62, 84), (120, 200, 255)

EYE_X, EYE_Y = 12 * MM, HEIGHT / 2 + 3.5 * MM  # from the middle of the picture, and from its top
RX, RY = 9 * MM, 12.5 * MM
PUPIL = 4.25 * MM
LID, SLOPE = -0.786, 0.36
CLOSED = 0.42  # where the lids meet

BOLT = ((0.3, -1.15), (-0.66, 0.16), (-0.08, 0.16), (-0.3, 1.15), (0.66, -0.2), (0.08, -0.2))


@dataclass(frozen=True)
class Eye:
    size: float = 1.0
    x: float = 0.0  # where it looks, from -1 to 1. Positive is right on the picture
    y: float = 0.0  # positive is down
    lid: float = LID  # height of the cut in the middle of the eye: -1 is its top, 1 its bottom
    slope: float = SLOPE  # of the cut. Positive: lower towards the nose, which looks determined. Negative looks sad
    cheek: float = 0.0  # how far a round cheek pushes up from below, as in a smile
    pupil: float = 1.0
    shape: str = "round"  # of the pupil, or "heart", "star", "bolt"
    light: float = 1.0  # of the whole eye
    shut: bool = False


@dataclass(frozen=True)
class Look:
    left: Eye = Eye()
    right: Eye = Eye()
    color: tuple = AMBER
    dx: float = 0.0
    dy: float = 0.0
    z: tuple = ()  # of someone asleep: (x, y, size, strength)


def both(eye: Eye = Eye(), **rest) -> Look:
    return Look(eye, eye, **rest)


def _shape(name: str, x: float, y: float, r: float) -> list[tuple[float, float]]:
    if name == "bolt":
        return [(x + r * px, y + r * py) for px, py in BOLT]
    if name == "star":
        return [(x + r * k * math.sin(math.pi * i / 5), y - r * k * math.cos(math.pi * i / 5)) for i in range(10) for k in ((1, 0.46)[i % 2],)]
    turns = [2 * math.pi * i / 90 for i in range(90)]
    return [(x + r * math.sin(a) ** 3, y - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2.5) / 16) for a in turns]


def _eye(picture: Image.Image, eye: Eye, look: Look, side: int) -> None:
    s = LARGE
    cx, cy = (WIDTH / 2 + side * EYE_X + look.dx) * s, (EYE_Y + look.dy) * s
    rx, ry = RX * eye.size * s, RY * eye.size * s
    color = tuple(round(c * eye.light) for c in look.color)
    if eye.shut:  # one soft line
        pen, w = ImageDraw.Draw(picture), 4.5 * s
        for i in range(161):
            across = i / 80 - 1
            x, y = cx + across * (rx - w), cy + ry * CLOSED - (across ** 2 - 0.5) * ry * 0.16
            pen.ellipse((x - w, y - w, x + w, y + w), fill=color)
        return

    mask = Image.new("L", picture.size)
    pen = ImageDraw.Draw(mask)
    pen.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    r = PUPIL * eye.pupil * eye.size * s
    x, y = cx - side * 1.5 * MM * s + eye.x * (rx - r) * 0.7, cy + 0.5 * MM * s + eye.y * (ry - r) * 0.7
    if eye.shape == "round":
        pen.ellipse((x - r, y - r, x + r, y + r), fill=0)
        dot, hx, hy = r * 0.306, x + r * 0.353, y - r * 0.353
        pen.ellipse((hx - dot, hy - dot, hx + dot, hy + dot), fill=255)
    else:
        pen.polygon(_shape(eye.shape, cx, y, r), fill=0)

    def lid(at: float) -> float:
        return cy + eye.lid * ry - side * eye.slope * (at - cx)

    pen.polygon([(cx - 2 * rx, lid(cx - 2 * rx)), (cx + 2 * rx, lid(cx + 2 * rx)), (cx + 2 * rx, -9999), (cx - 2 * rx, -9999)], fill=0)
    if eye.cheek > 0:
        top = cy + ry * (1 - 1.1 * eye.cheek)
        wide = rx * (1.25 if eye.cheek > 1 else 3)  # only a smile is really round
        pen.ellipse((cx - wide, top, cx + wide, top + 2.2 * ry), fill=0)
    picture.paste(color, (0, 0, *picture.size), mask)


def draw(look: Look) -> Image.Image:
    picture = Image.new("RGB", (WIDTH * LARGE, HEIGHT * LARGE), BLACK)
    _eye(picture, look.left, look, -1)
    _eye(picture, look.right, look, 1)
    if look.z:
        x, y, r, strength = (v * LARGE for v in look.z)
        color = tuple(round(c * max(0.0, min(1.0, strength / LARGE))) for c in look.color)
        ImageDraw.Draw(picture).line([(x - r, y - r), (x + r, y - r), (x - r, y + r), (x + r, y + r)], fill=color, width=round(r * 0.5), joint="curve")
    return picture.resize((WIDTH, HEIGHT), Image.Resampling.BOX)


def closing(look: Look, shut: float) -> Look:
    """The same look with its lids closed this far, for blinking and for changing to another look."""
    def close(eye: Eye) -> Eye:
        if shut >= 0.98 or eye.shut:
            return replace(eye, shut=True)
        return replace(eye, lid=eye.lid + (CLOSED - eye.lid) * shut, slope=eye.slope * (1 - shut), cheek=eye.cheek * (1 - shut))
    return replace(look, left=close(look.left), right=close(look.right), z=())


# What Rusty can show

def wave(t: float, times: float = 1, late: float = 0) -> float:
    """From -1 to 1, `times` in one round."""
    return math.sin(2 * math.pi * (t * times - late))


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def path(t: float, *stops: tuple[float, float]) -> float:
    """A value that moves softly from stop to stop: (time, value)."""
    for (t0, a), (t1, b) in zip(stops, stops[1:]):
        if t <= t1:
            return a + (b - a) * smooth((t - t0) / (t1 - t0))
    return stops[-1][1]


def idle(t: float) -> Look:
    return both()


def glance(t: float) -> Look:
    return both(Eye(x=path(t, (0, 0), (0.12, -0.9), (0.4, -0.9), (0.54, 0.9), (0.84, 0.9), (1, 0))))


def listening(t: float) -> Look:
    beat = wave(t)
    return both(Eye(size=1.03, lid=-1.0, slope=0.12, pupil=1.18 + 0.08 * beat), color=GREEN)


def thinking(t: float) -> Look:
    x = 0.75 * wave(t)
    return Look(Eye(x=x, y=-0.62, lid=-0.72, slope=0.1), Eye(x=x, y=-0.62, lid=-1.1, slope=0), color=GREEN)


def talking(t: float) -> Look:
    up = abs(wave(t, 1.5))
    return both(Eye(lid=-0.85 - 0.1 * up, slope=0.2, cheek=0.12 + 0.16 * up), dy=-3 * up, color=GREEN)


def flying(t: float) -> Look:
    return both(Eye(size=1.06, lid=-1.2, slope=0, pupil=0.55, x=0.18 * wave(t, 4), y=0.15 + 0.2 * wave(t)), dx=1.6 * wave(t, 5), dy=3 * wave(t, 1, 0.25))


def interrupted(t: float) -> Look:
    """Once: startled, then one lid comes down, and it listens."""
    pop = path(t, (0, 0), (0.12, 1), (0.34, 1), (0.6, 0), (1, 0))
    doubt = path(t, (0, 0), (0.4, 0), (0.6, 1), (1, 1))
    wide = Eye(size=1 + 0.06 * pop, lid=LID - 0.4 * max(pop, doubt), slope=SLOPE * (1 - max(pop, doubt)), pupil=1 - 0.4 * pop)
    return Look(replace(wide, lid=wide.lid + 0.66 * doubt, slope=wide.slope + 0.3 * doubt), wide, color=GREEN, dx=2.2 * wave(t, 9) * pop)


def dazzled(t: float) -> Look:
    return both(Eye(size=1.03, lid=-1.2, slope=0, shape="star", pupil=1.75 + 0.15 * wave(t, 2)))


def in_love(t: float) -> Look:
    beat = max(0.0, wave(t, 2)) ** 3 + 0.6 * max(0.0, wave(t, 2, 0.16)) ** 3
    return both(Eye(size=1.03, lid=-1.2, slope=0, shape="heart", pupil=1.5 + 0.25 * beat), color=RED)


def happy(t: float) -> Look:
    up = abs(wave(t, 1))
    return both(Eye(lid=-1.2, slope=0, cheek=1.3, pupil=0), dy=14 - 5 * up)


def cold(t: float) -> Look:
    return both(Eye(lid=-0.36, slope=-0.12, cheek=0.42, pupil=0.8), dx=2.4 * wave(t, 9), color=BLUE)


def sad(t: float) -> Look:
    return both(Eye(lid=-0.55, slope=-0.5, y=0.45 + 0.08 * wave(t), pupil=1.05), dy=2 * wave(t))


def low_battery(t: float) -> Look:
    """The eyes lose their light twice in each round, and the lids get heavy."""
    light = path(t, (0, 1), (0.42, 1), (0.47, 0.35), (0.52, 0.9), (0.57, 0.3), (0.7, 0.38), (0.86, 1), (1, 1))
    tired = path(t, (0, 0), (0.42, 0), (0.62, 1), (0.72, 1), (0.92, 0), (1, 0))
    return both(Eye(lid=-0.76 + 0.2 * tired, slope=-0.22, shape="bolt", pupil=1.9, y=0.35, light=light))


def low_battery_talking(t: float) -> Look:
    """The same in a conversation. It is green like all of them, because what Rusty hears goes to the internet."""
    return replace(low_battery(t), color=GREEN)


def sleeping(t: float) -> Look:
    return both(Eye(shut=True, light=0.8), dy=2 * wave(t), z=(270 + 22 * t, 86 - 50 * t, 6 + 6 * t, 2 * min(2 * t, 1 - t)))


@dataclass(frozen=True)
class Expression:
    look: Callable[[float], Look]  # at a part of the round, from 0 to 1
    seconds: float = 0.0  # of one round. 0: it doesn't move
    once: bool = False


EXPRESSIONS = {
    "idle": Expression(idle),
    "glance": Expression(glance, 2.4, once=True),
    "listening": Expression(listening, 1.6),
    "thinking": Expression(thinking, 2.4),
    "talking": Expression(talking, 1.2),
    "interrupted": Expression(interrupted, 1.6, once=True),
    "flying": Expression(flying, 1.0),
    "dazzled": Expression(dazzled, 1.6),
    "in love": Expression(in_love, 1.8),
    "happy": Expression(happy, 0.9),
    "cold": Expression(cold, 2.0),
    "sad": Expression(sad, 2.4),
    "low battery": Expression(low_battery, 3.2),
    "low battery talking": Expression(low_battery_talking, 3.2),
    "sleeping": Expression(sleeping, 4.0),
}


def frames(expression: Expression) -> list[Image.Image]:
    count = max(1, round(expression.seconds * FPS))
    return [draw(expression.look(i / count)) for i in range(count)]
