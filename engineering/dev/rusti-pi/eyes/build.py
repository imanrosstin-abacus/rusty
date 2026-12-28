"""Saves the frames of Rusty's eyes for the Pi, in app/eyes: python eyes/build.py

One file for each expression: a line of JSON, then its frames, each packed with zlib. First come the frames of the
expression, then those in which it closes its eyes. A frame has the pixels as the display wants them, 2 bytes each.
"""

from __future__ import annotations

import json
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

import draw

FOLDER = Path(__file__).parent.parent / "app" / "eyes"
CLOSING = (0.45, 0.85, 1.0)


def pixels(picture: Image.Image) -> bytes:
    """5 bits of red, 6 of green and 5 of blue."""
    color = np.asarray(picture).astype(np.uint16)
    return ((color[..., 0] >> 3) << 11 | (color[..., 1] >> 2) << 5 | color[..., 2] >> 3).astype("<u2").tobytes()


def main() -> None:
    FOLDER.mkdir(exist_ok=True)
    for old in FOLDER.glob("*.eyes"):
        old.unlink()
    total = 0
    for name, expression in draw.EXPRESSIONS.items():
        frames = draw.frames(expression)
        closing = [draw.draw(draw.closing(expression.look(0), shut)) for shut in CLOSING]
        packed = [zlib.compress(pixels(frame), 9) for frame in frames + closing]
        about = {"width": draw.WIDTH, "height": draw.HEIGHT, "fps": draw.FPS, "once": expression.once,
                 "closing": len(closing), "sizes": [len(p) for p in packed]}
        data = json.dumps(about).encode() + b"\n" + b"".join(packed)
        (FOLDER / f"{name.replace(' ', '-')}.eyes").write_bytes(data)
        total += len(data)
    print(f"{len(draw.EXPRESSIONS)} expressions, {total / 1e6:.1f} MB, in {FOLDER}")


if __name__ == "__main__":
    main()
