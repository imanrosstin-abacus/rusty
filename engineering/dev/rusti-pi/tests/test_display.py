import time

import pytest
from fastapi.testclient import TestClient

from app import display
from app.display import ASLEEP, AWAKE, AWAKE_S, EYES, Awake, find, picture
from app.main import app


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
        assert color(asleep, 320, x, y) == display._pixel(ASLEEP)
        assert color(awake, 320, x, y) == display._pixel(AWAKE)
    for x in (96, 224):
        assert color(asleep, 320, x, 120) == color(awake, 320, x, 120) == display._pixel(EYES)


def test_colors():
    assert display._pixel((255, 0, 0)) == b"\x00\xf8"
    assert display._pixel((0, 255, 0)) == b"\xe0\x07"
    assert display._pixel((0, 0, 255)) == b"\x1f\x00"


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
    monkeypatch.setattr(display.Display.__init__, "__defaults__", (screen.parent / "system",))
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
