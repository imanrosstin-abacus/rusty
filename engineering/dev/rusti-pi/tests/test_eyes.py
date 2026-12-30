import sys
from pathlib import Path

import pytest

from app.display import LOW, LOW_TALKING, REACTIONS
from app.face import GLANCE, IDLE, LISTENING, SLEEPING, SUDDEN

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).parent.parent / "eyes"))
import build  # noqa: E402
import draw  # noqa: E402


def test_every_expression_that_is_used_is_drawn():
    names = {name.replace(" ", "-") for name in draw.EXPRESSIONS}
    assert {*REACTIONS, *SUDDEN, LOW, LOW_TALKING, IDLE, GLANCE, LISTENING, SLEEPING} <= names
    assert {"thinking", "talking", "happy", "sad", "in-love", "dazzled"} <= names  # from the voice program


@pytest.mark.parametrize("name, expression", draw.EXPRESSIONS.items())
def test_repeats_without_a_jump(name, expression):
    if expression.once or not expression.seconds:
        return
    first, second, last = (np.asarray(draw.draw(expression.look(t)), int) for t in (0, 1 / 15 / expression.seconds, 1 - 1e-6))
    assert abs(first - last).mean() <= abs(first - second).mean() + 0.2


def test_colors():
    from PIL import Image

    assert [build.pixels(Image.new("RGB", (1, 1), c)) for c in ((255, 0, 0), (0, 255, 0), (0, 0, 255))] == [
        b"\x00\xf8", b"\xe0\x07", b"\x1f\x00"]
