import time

import pytest
from fastapi.testclient import TestClient

from app import display, face
from app.display import AWAKE_S, Awake, find
from app.face import ASLEEP, AWAKE, BLINK_S, CLOSED, EYES, Face, Look
from app.main import app


def picture(width, height, awake=False, **look) -> bytes:
    return b"".join(face.picture(width, height, Look(awake, **look)))


def color(image: bytes, width: int, x: int, y: int) -> bytes:
    return image[(y * width + x) * 2:][:2]


@pytest.fixture
def screen(tmp_path):
    """As the driver offers it: the pixels in one file, and what it is in others."""
    about = tmp_path / "system" / "fb0"
    about.mkdir(parents=True)
    for name, text in (("name", "fb_ili9341\n"), ("bits_per_pixel", "16\n"), ("virtual_size", "320,240\n")):
        (about / name).write_text(text)
    file = tmp_path / "fb0"
    file.write_bytes(bytes(320 * 240 * 2))
    return file


def test_only_the_background_changes():
    asleep, awake = picture(320, 240, False), picture(320, 240, True)
    assert len(asleep) == len(awake) == 320 * 240 * 2
    for x, y in ((0, 0), (319, 239), (160, 120)):
        assert color(asleep, 320, x, y) == face._pixel(ASLEEP)
        assert color(awake, 320, x, y) == face._pixel(AWAKE)
    for x in (96, 224):
        assert color(asleep, 320, x, 120) == color(awake, 320, x, 120) == face._pixel(EYES)


def test_colors():
    assert face._pixel((255, 0, 0)) == b"\x00\xf8"
    assert face._pixel((0, 255, 0)) == b"\xe0\x07"
    assert face._pixel((0, 0, 255)) == b"\x1f\x00"


def test_goes_back_when_the_voice_program_dies():
    now = [100.0]
    awake = Awake(lambda: now[0])
    assert not awake
    awake.set(True)
    now[0] += AWAKE_S - 1
    assert awake
    awake.set(True)
    now[0] += AWAKE_S - 1
    assert awake
    now[0] += 2
    assert not awake


def test_never_draws_on_a_monitor(screen):
    system = screen.parent / "system"
    assert find(str(screen.parent / "fb*"), system) == (screen, 320, 240)
    (system / "fb0" / "name").write_text("vc4drmfb\n")
    assert find(str(screen.parent / "fb*"), system) is None


def wait_for(check):
    end = time.monotonic() + 5
    while not check():
        assert time.monotonic() < end
        time.sleep(0.01)


def test_the_voice_program_changes_the_background(screen, monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.setenv("DISPLAY_DEVICE", str(screen.parent / "fb*"))
    monkeypatch.setattr(display.Display.__init__, "__defaults__", (lambda: False, screen.parent / "system"))
    with TestClient(app) as client:
        wait_for(lambda: screen.read_bytes() == picture(320, 240, False))
        assert client.get("/health").json()["display"] == "connected"
        assert client.put("/talking", json={"awake": True}).status_code == 204
        wait_for(lambda: screen.read_bytes() == picture(320, 240, True))
        client.put("/talking", json={"awake": False})
        wait_for(lambda: screen.read_bytes() == picture(320, 240, False))


def test_without_a_display(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.setenv("DISPLAY_DEVICE", str(tmp_path / "fb*"))
    with TestClient(app) as client:
        assert client.get("/health").json()["display"] == "disconnected"
        assert client.put("/talking", json={"awake": True}).status_code == 204


# What the eyes do

def play(rusty: Face, start: float, seconds: float, **state) -> list[Look]:
    now, looks = start, []
    while now < start + seconds:
        looks.append(rusty.look(now, **{"awake": False, "thinking": False, "sleepy": False, **state}))
        now += max(rusty.wait, 0.001)
    return looks


def test_blinks_and_rests_in_between():
    looks = play(Face(lambda low, high: 4.0), 100, 10)
    assert sum(a.open >= 0.5 > b.open for a, b in zip(looks, looks[1:])) == 2
    assert looks[-1] == Look()
    assert len(looks) < 10 + 2 * (BLINK_S * 15 + 2) + 2  # once a second, except for the two blinks


def test_looks_around_while_thinking_and_then_straight():
    rusty = Face()
    looks = play(rusty, 100, 3, awake=True, thinking=True)
    assert min(look.x for look in looks) < -0.04 and max(look.x for look in looks) > 0.04
    assert looks[-1].y < 0
    after = play(rusty, 103, 1, awake=True)
    assert (after[-1].x, after[-1].y) == (0, 0)


def test_closes_its_eyes_unless_it_is_awake():
    rusty = Face()
    assert play(rusty, 100, 20, sleepy=True)[-1].open == 0
    assert all(look.open == 0 for look in play(rusty, 120, 20, sleepy=True))  # no blinking
    assert play(rusty, 140, 1, sleepy=True, awake=True)[-1].open == 1


def test_eyes_stay_on_the_picture():
    for x in (-face.LOOK_X, face.LOOK_X):
        for y in (-face.LOOK_Y, face.LOOK_Y):
            rows = face.picture(320, 240, Look(True, 1, x, y))
            assert len(rows) == 240 and all(len(row) == 640 for row in rows)
    closed = face.picture(320, 240, Look(open=0))
    assert 2 <= sum(row != closed[0] for row in closed) <= 240 / 2 * CLOSED + 2


def test_writes_only_what_changed(tmp_path):
    file = tmp_path / "fb"
    file.write_bytes(bytes(320 * 240 * 2))
    before = face.picture(320, 240, Look())
    after = face.picture(320, 240, Look(open=0.5))
    with file.open("r+b", buffering=0) as screen:
        display._write_changes(screen, [b""] * 240, before)
        assert screen.tell() == 320 * 240 * 2
        display._write_changes(screen, before, after)
        assert screen.tell() < 320 * 200 * 2
    assert file.read_bytes() == b"".join(after)
