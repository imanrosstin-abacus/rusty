"""Draws Rusty's eyes. `EXPRESSIONS` at the end says what each one does; everything above only draws it.

It runs on the development machine, because it needs Pillow and takes a while. `build.py` saves the frames for the Pi.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT = 320, 240
FPS = 15
LARGE = 3  # drawn this much larger, and then made smaller, for smooth edges

BACK = (6, 8, 26)
LID, LID_LOW, LID_EDGE = (176, 76, 38), (120, 46, 24), (58, 20, 12)
BROW = (255, 132, 48)
RED, GOLD = (255, 46, 84), (255, 214, 64)


@dataclass(frozen=True)
class Colors:
    """Each from the middle to the edge."""

    ball: tuple = ((255, 252, 244), (176, 190, 222))
    iris: tuple = ((255, 196, 72), (214, 92, 20))


AMBER = Colors()
# What Rusty hears goes to the internet. No other expression is green
GREEN = Colors(((176, 255, 190), (0, 205, 88)), ((0, 150, 78), (0, 74, 46)))
ICE = Colors(iris=((214, 246, 255), (64, 150, 220)))

EYES = (94, 226)
MIDDLE, RX, RY = 142, 50, 60


@dataclass(frozen=True)
class Eye:
    size: float = 1.0
    x: float = 0.0  # where it looks, from -1 to 1. Positive is right on the picture
    y: float = 0.0  # positive is down
    iris: float = 1.0
    pupil: float = 1.0
    shape: str = "round"  # of the pupil, or "heart", "star", "bolt". "arc": the whole eye is a laughing arc
    light: float = 1.0  # of a bolt. 0: it is nearly out
    upper: float = 0.0  # how far the upper lid is closed
    lower: float = 0.0
    slant: float = 0.0  # of the upper lid. Positive: lower on the inside, which looks strict
    brow: float = 0.0  # higher is positive
    brow_slant: float = 0.0  # positive: lower on the inside
    bend: float = 1.0  # of the brow


@dataclass(frozen=True)
class Look:
    left: Eye = Eye()
    right: Eye = Eye()
    colors: Colors = AMBER
    glow: float = 0.0
    dx: float = 0.0  # the whole face
    dy: float = 0.0
    extra: tuple = ()  # (name, x, y, size, strength)


def both(eye: Eye = Eye(), other: dict | None = None, **rest) -> Look:
    return Look(eye, replace(eye, **(other or {})), **rest)


# Drawing

def _points(function: Callable[[float], tuple[float, float]], n: int = 60) -> list[tuple[float, float]]:
    return [function(i / (n - 1)) for i in range(n)]


BOLT = ((0.26, -1.12), (-0.62, 0.14), (-0.08, 0.14), (-0.3, 1.12), (0.62, -0.2), (0.08, -0.2))


def _shape(name: str, x: float, y: float, r: float) -> list[tuple[float, float]]:
    if name == "heart":
        def heart(t: float) -> tuple[float, float]:
            a = 2 * math.pi * t
            return (x + r * 16 * math.sin(a) ** 3 / 15,
                    y - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2.5) / 15)
        return _points(heart, 90)
    if name == "bolt":
        return [(x + r * px, y + r * py) for px, py in BOLT]
    corners = {"star": 5, "sparkle": 4}[name]
    inner = {"star": 0.48, "sparkle": 0.2}[name]
    return [(x + r * (1 if i % 2 == 0 else inner) * math.sin(math.pi * i / corners),
             y - r * (1 if i % 2 == 0 else inner) * math.cos(math.pi * i / corners)) for i in range(2 * corners)]


def _ball(width: int, height: int, colors: tuple, start: float = 0.0, dark_edge: float = 0.0) -> Image.Image:
    """Its color changes from the middle to the edge, beginning at `start`."""
    x, y = np.linspace(-1, 1, width)[None, :], np.linspace(-1, 1, height)[:, None]
    far = np.clip((np.hypot(x, y - 0.1) - start) / (1 - start), 0, 1)[..., None] ** (1 + start)
    color = np.array(colors[0]) * (1 - far) + np.array(colors[1]) * far
    color *= 1 - dark_edge * np.clip((far - 0.82) / 0.18, 0, 1)
    return Image.fromarray(color.astype(np.uint8))


def _disc(size: int) -> Image.Image:
    mask = Image.new("L", (size, size))
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    return mask


def _eye(picture: Image.Image, eye: Eye, look: Look, side: int) -> None:
    s = LARGE
    cx, cy = (EYES[side > 0] + look.dx) * s, (MIDDLE + look.dy) * s
    rx, ry = RX * eye.size * s, RY * eye.size * s
    inward = -side  # the direction of the nose on the picture
    _brow(ImageDraw.Draw(picture), eye, cx, cy, inward)

    if eye.shape == "arc":
        pen = ImageDraw.Draw(picture)
        for x, y in _points(lambda t: (cx + (2 * t - 1) * rx * 0.86, cy + ry * 0.24 - (1 - (2 * t - 1) ** 2) * ry * 0.72), 160):
            w = 8.5 * s * (1 - 0.35 * ((x - cx) / rx) ** 2)
            pen.ellipse((x - w, y - w, x + w, y + w), fill=look.colors.ball[0])
        return

    box = (cx - rx, cy - ry, cx + rx, cy + ry)
    if look.glow:
        halo, g = Image.new("L", picture.size), 11 * s
        ImageDraw.Draw(halo).ellipse((box[0] - g, box[1] - g, box[2] + g, box[3] + g), fill=round(215 * look.glow))
        halo = halo.resize((halo.width // 6, halo.height // 6)).filter(ImageFilter.GaussianBlur(3)).resize(halo.size)
        picture.paste(look.colors.ball[1], (0, 0), halo)

    ball = Image.new("RGB", picture.size, look.colors.ball[1])
    ball.paste(_ball(round(rx / 2), round(ry / 2), look.colors.ball, start=0.5).resize((round(2 * rx), round(2 * ry))),
               (round(cx - rx), round(cy - ry)))
    pen = ImageDraw.Draw(ball)

    # The iris and the pupil
    r = 30 * eye.size * eye.iris * s
    x, y = cx + eye.x * (rx - r * 0.72), cy + eye.y * (ry - r * 0.8)
    if eye.shape == "round":
        d = round(2 * r)
        ball.paste(_ball(d, d, look.colors.iris, dark_edge=0.55), (round(x - r), round(y - r)), _disc(d))
        p = r * 0.56 * eye.pupil
        pen.ellipse((x - p, y - p, x + p, y + p), fill=(14, 8, 12))
        lights = ((x - r * 0.36, y - r * 0.42, r * 0.27), (x + r * 0.34, y + r * 0.36, r * 0.13))
    else:
        size, color = r * 1.12 * eye.pupil, RED if eye.shape == "heart" else GOLD
        if eye.shape == "star":  # in a night sky
            d = round(2.5 * r)
            ball.paste(_ball(d, d, ((112, 70, 220), (40, 16, 110))), (round(x - d / 2), round(y - d / 2)), _disc(d))
        if eye.shape == "bolt":  # on something dark, so that it seems to shine
            d = round(2.7 * r)
            ball.paste(_ball(d, d, ((58, 50, 92), (16, 14, 44))), (round(x - d / 2), round(y - d / 2)), _disc(d))
            color = tuple(round(c * (0.4 + 0.6 * eye.light)) for c in GOLD)
        pen.polygon(_shape(eye.shape, x, y + size * 0.07, size * 1.1), fill=tuple(c * 6 // 10 for c in color))
        pen.polygon(_shape(eye.shape, x, y, size), fill=color)
        lights = () if eye.shape == "bolt" else ((x - r * (0.5 if eye.shape == "heart" else 0.1), y - r * (0.42 if eye.shape == "heart" else 0.3), r * 0.19),)
    for hx, hy, h in lights:
        pen.ellipse((hx - h, hy - h, hx + h, hy + h), fill=(255, 255, 255))

    # The lids
    shut = eye.upper + eye.lower >= 0.98

    def upper(t: float) -> tuple[float, float]:
        across = 2 * t - 1
        if shut:  # they meet below the middle
            return cx + across * rx * 1.1, cy + ry * 0.2 + (1 - across ** 2) * ry * 0.36
        curve = (1 - across ** 2) * (0.35 * eye.upper - 0.15 * (eye.upper < 0.7)) * ry
        return cx + across * rx * 1.1, cy - ry + 1.72 * ry * eye.upper + curve + eye.slant * across * inward * ry * 0.45

    def lower(t: float) -> tuple[float, float]:
        across = 2 * t - 1
        return cx + across * rx * 1.1, cy + ry - 1.44 * ry * eye.lower - (1 - across ** 2) * ry * 0.62 * min(1, eye.lower * 2.5)

    def lid(edge: list, down: int, color: tuple, line: float) -> None:
        end = cy + down * ry * 1.9
        pen.polygon([*edge, (cx + rx * 1.2, end), (cx - rx * 1.2, end)], fill=color)
        if line:
            pen.line(edge, fill=LID_EDGE, width=round(line * s), joint="curve")

    if eye.lower > 0.01 and not shut:
        lid(_points(lower), 1, LID_LOW, 2.7)
    if eye.upper > 0.01:
        if shut:
            lid(_points(upper), 1, LID_LOW, 0)
        lid(_points(upper), -1, LID, 5.8 if shut else 3.4)
    mask = Image.new("L", picture.size)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    picture.paste(ball, (0, 0), mask)


def _brow(pen: ImageDraw.ImageDraw, eye: Eye, cx: float, cy: float, inward: int) -> None:
    s = LARGE
    by = cy - (RY + 21 + 15 * eye.brow) * s
    half = 40 * s

    def brow(t: float) -> tuple[float, float]:
        across = 2 * t - 1
        return cx + across * half, by - (1 - across ** 2) * 11 * eye.bend * s + eye.brow_slant * across * inward * 13 * s

    for x, y in _points(brow, 120):  # thicker towards the nose
        w = (6 + 1.8 * inward * (x - cx) / half) * s
        pen.ellipse((x - w, y - w, x + w, y + w), fill=BROW)


def _extra(picture: Image.Image, name: str, x: float, y: float, size: float, strength: float) -> None:
    s = LARGE
    mask = Image.new("L", picture.size)
    pen, level = ImageDraw.Draw(mask), round(255 * max(0.0, min(1.0, strength)))
    x, y, r = x * s, y * s, size * s
    color = {"heart": RED, "sparkle": (255, 244, 190), "z": (150, 176, 255), "flake": (196, 232, 255)}[name]
    if name in ("heart", "sparkle"):
        pen.polygon(_shape(name, x, y, r), fill=level)
    elif name == "z":
        pen.line([(x - r, y - r), (x + r, y - r), (x - r, y + r), (x + r, y + r)], fill=level, width=round(r * 0.45), joint="curve")
    elif name == "flake":
        for i in range(3):
            a = math.pi * i / 3
            pen.line([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], fill=level, width=round(1.6 * s))
    picture.paste(color, (0, 0, *picture.size), mask)


def draw(look: Look) -> Image.Image:
    picture = Image.new("RGB", (WIDTH * LARGE, HEIGHT * LARGE), BACK)
    _eye(picture, look.left, look, -1)
    _eye(picture, look.right, look, 1)
    for extra in look.extra:
        _extra(picture, *extra)
    return picture.resize((WIDTH, HEIGHT), Image.Resampling.BOX)


def closing(look: Look, shut: float) -> Look:
    """The same look with its lids closed this far, for blinking and for changing to another look."""
    def close(eye: Eye) -> Eye:
        if eye.shape == "arc":  # it is closed already
            return replace(eye, shape="round", upper=1)
        return replace(eye, upper=eye.upper + (1 - eye.upper) * shut, lower=eye.lower * (1 - shut),
                       slant=eye.slant * (1 - shut), brow=eye.brow - 0.35 * shut)
    return replace(look, left=close(look.left), right=close(look.right), extra=())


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
    return both(Eye(upper=0.16))


def glance(t: float) -> Look:
    x = path(t, (0, 0), (0.12, -0.8), (0.4, -0.8), (0.54, 0.8), (0.84, 0.8), (1, 0))
    return both(Eye(x=0.8 * x, upper=0.16, brow=0.25 * abs(x)))


def listening(t: float) -> Look:
    beat = wave(t)
    return both(Eye(size=1.06, iris=1.1, pupil=1.1 + 0.07 * beat, brow=0.8 + 0.08 * beat), colors=GREEN, glow=0.7 + 0.3 * beat)


def thinking(t: float) -> Look:
    x = 0.7 * wave(t)
    return Look(Eye(x=x, y=-0.75, upper=0.3, lower=0.1, brow=-0.3, brow_slant=0.4, bend=0.6),
                Eye(x=x, y=-0.75, upper=0.06, lower=0.06, brow=0.85 + 0.12 * wave(t, 2), bend=1.3), colors=GREEN, glow=0.45)


def talking(t: float) -> Look:
    up = abs(wave(t, 1.5))
    return both(Eye(upper=0.05, lower=0.1 + 0.09 * up, brow=0.3 + 0.4 * up, bend=1.2), dy=-3 * up, colors=GREEN, glow=0.45)


def flying(t: float) -> Look:
    shake = wave(t, 5)
    return both(Eye(size=1.13, iris=0.7, pupil=0.75, x=0.15 * wave(t, 4), y=0.2 + 0.2 * wave(t), brow=0.95 + 0.1 * shake, brow_slant=-0.45, bend=1.3),
                dx=1.6 * shake, dy=3 * wave(t, 1, 0.25) + 5)


def interrupted(t: float) -> Look:
    """Once: startled, then a raised brow, then it listens."""
    pop = path(t, (0, 0), (0.12, 1), (0.34, 1), (0.6, 0), (1, 0))
    doubt = path(t, (0, 0), (0.4, 0), (0.6, 1), (1, 1))
    left = Eye(size=1 + 0.14 * pop, iris=1 - 0.4 * pop, pupil=1 - 0.25 * pop, upper=0.36 * doubt, brow=1.1 * pop - 0.4 * doubt, brow_slant=0.55 * doubt, bend=1 - 0.5 * doubt)
    right = replace(left, upper=0, brow=1.1 * pop + 0.9 * doubt, brow_slant=0, bend=1 + 0.4 * doubt)
    return Look(left, right, colors=GREEN, glow=0.45, dy=5 * pop, dx=2.2 * wave(t, 9) * pop)


def dazzled(t: float) -> Look:
    twinkle = tuple(("sparkle", x, y, 14 * max(0.0, wave(t, 1, late)), 1) for x, y, late in ((160, 96, 0), (26, 210, 0.33), (296, 214, 0.66)))
    return both(Eye(size=1.07, iris=1.1, shape="star", pupil=1 + 0.08 * wave(t, 2), brow=0.9, bend=1.3), extra=twinkle)


def in_love(t: float) -> Look:
    beat = max(0.0, wave(t, 2)) ** 3 + 0.6 * max(0.0, wave(t, 2, 0.16)) ** 3
    rise = t % 1
    return both(Eye(size=1.04, shape="heart", pupil=1.02 + 0.2 * beat, upper=0.05, lower=0.12, brow=0.6, brow_slant=-0.3, bend=1.3),
                extra=(("heart", 160 + 5 * wave(rise), 215 - 165 * rise, 9, 1.6 * (1 - rise)),))


def happy(t: float) -> Look:
    up = abs(wave(t, 1))
    return both(Eye(shape="arc", brow=0.35 + 0.3 * up, bend=1.3), dy=-4 * up)


def cold(t: float) -> Look:
    snow = tuple(("flake", x, (y + 240 * t) % 260 - 10, 7, 1) for x, y in ((22, 20), (160, 130), (300, 210)))
    return both(Eye(iris=0.9, pupil=0.85, upper=0.32, lower=0.16, slant=-0.2, brow=0, brow_slant=-0.8, bend=0.6), colors=ICE, dx=2.4 * wave(t, 9), extra=snow)


def sad(t: float) -> Look:
    return both(Eye(iris=1.08, pupil=1.1, y=0.35 + 0.08 * wave(t), upper=0.28, slant=-0.5, brow=0.1 + 0.08 * wave(t), brow_slant=-0.95, bend=0.6))


def low_battery(t: float) -> Look:
    """Tired lids, and a bolt that flickers twice in each round."""
    light = path(t, (0, 1), (0.42, 1), (0.47, 0.1), (0.52, 0.85), (0.57, 0), (0.7, 0.15), (0.86, 1), (1, 1))
    tired = path(t, (0, 0), (0.42, 0), (0.62, 1), (0.72, 1), (0.92, 0), (1, 0))
    return both(Eye(shape="bolt", light=light, pupil=0.88, y=0.1, upper=0.2 + 0.16 * tired, slant=-0.25, brow=-0.1 - 0.35 * tired,
                    brow_slant=-0.7, bend=0.6), dy=2.5 * tired)


def low_battery_talking(t: float) -> Look:
    """The same in a conversation. It is green like all of them, because what Rusty hears goes to the internet."""
    return replace(low_battery(t), colors=GREEN, glow=0.6)


def sleeping(t: float) -> Look:
    breath, zs = wave(t), []
    for late in (0, 0.5):
        rise = (t + late) % 1
        zs.append(("z", 268 + 30 * rise, 78 - 58 * rise, 5 + 7 * rise, 1.7 * min(rise * 2, 1 - rise)))
    return both(Eye(upper=1, brow=-0.35 + 0.1 * breath, bend=0.8), dy=2 * breath, extra=tuple(zs))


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
