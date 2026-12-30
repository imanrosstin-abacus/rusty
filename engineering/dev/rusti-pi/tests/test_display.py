import json
import time
import zlib

import pytest
from fastapi.testclient import TestClient

from app import display
from app.display import AWAKE_S, LOW, LOW_TALKING, OFF, OFF_AFTER_S, REACTIONS, Feelings, find
from app.face import GLANCE, IDLE, Clip, Face, load
from app.light import Light
from app.main import app

FPS = 15


def make(name, frames=6, once=False):
    return Clip(320, 240, FPS, once, tuple(f"{name} {i}".encode() for i in range(frames)),
                tuple(f"{name} closing {i}".encode() for i in range(3)))


CLIPS = {"idle": make("idle", 1), "glance": make("glance", once=True), "listening": make("listening"),
         "thinking": make("thinking"), "sleeping": make("sleeping"), "flying": make("flying"),
         "interrupted": make("interrupted", 4, once=True)}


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


@pytest.fixture
def eyes(tmp_path, monkeypatch):
    """A folder as eyes/build.py makes it, with pictures that say their name."""
    folder = tmp_path / "eyes"
    folder.mkdir()
    for name in ("idle", "listening", "in-love", "flying"):
        packed = [zlib.compress(text.encode().ljust(320 * 240 * 2, b".")) for text in (name, name + " closed")]
        about = {"width": 320, "height": 240, "fps": 50, "once": False, "closing": 1, "sizes": [len(p) for p in packed]}
        (folder / f"{name}.eyes").write_bytes(json.dumps(about).encode() + b"\n" + b"".join(packed))
    monkeypatch.setattr(display, "load", lambda: load(folder))
    return folder


def test_the_eyes_follow_the_voice_and_the_sensors(screen, eyes, monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.setenv("DISPLAY_DEVICE", str(screen.parent / "fb*"))
    monkeypatch.setattr(display.Display.__init__, "__defaults__", (screen.parent / "system",))

    def shows(name):
        wait_for(lambda: screen.read_bytes().rstrip(b".") == name.encode())

    with TestClient(app) as client:
        shows("idle")
        assert client.get("/health").json()["display"] == "connected"
        assert client.put("/talking", json={"awake": True}).status_code == 204
        shows("listening")
        client.put("/talking", json={"awake": True, "face": "in-love"})
        shows("in-love")
        app.state.feelings.react("flying")
        shows("flying")
        client.put("/talking", json={"awake": False})
        app.state.feelings._reaction_until = 0
        shows("idle")


def test_the_eyes_must_fit_the_display(screen, eyes):
    shows = display.Display(str(screen), Feelings(), Light(""), screen.parent / "system")
    with pytest.raises(OSError, match="drawn for"):
        shows._draw(screen, 240, 320)


def test_missing_eyes_are_told(tmp_path):
    with pytest.raises(OSError, match="build.py"):
        load(tmp_path)


def test_without_a_display(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.setenv("DISPLAY_DEVICE", str(tmp_path / "fb*"))
    with TestClient(app) as client:
        assert client.get("/health").json()["display"] == "disconnected"
        assert client.put("/talking", json={"awake": True}).status_code == 204


def test_feelings():
    now, asleep = [100.0], [False]
    feelings = Feelings(lambda: asleep[0], lambda: now[0])
    assert feelings.now() == "idle"
    asleep[0] = True
    assert feelings.now() == "sleeping"
    feelings.talk(True)
    assert feelings.now() == "listening"
    feelings.talk(True, "interrupted")
    feelings.talk(True, "listening")  # comes right after it, and must not hide it
    assert feelings.now() == "interrupted"
    now[0] += REACTIONS["interrupted"]
    assert feelings.now() == "listening"
    feelings.react("flying")
    feelings.talk(True, "thinking")
    assert feelings.now() == "flying"
    now[0] += REACTIONS["flying"]
    assert feelings.now() == "thinking"
    now[0] += AWAKE_S  # the voice program died
    assert feelings.now() == "sleeping"


def test_the_screen_is_off_after_a_long_sleep():
    now, asleep = [100.0], [True]
    feelings = Feelings(lambda: asleep[0], lambda: now[0])

    def after(seconds):
        now[0] += seconds
        return feelings.now()

    assert after(0) == "sleeping" and after(OFF_AFTER_S - 1) == "sleeping" and after(1) == OFF and after(9999) == OFF
    feelings.react("flying")
    assert after(0) == "flying"
    assert after(REACTIONS["flying"]) == "sleeping" and after(OFF_AFTER_S - 1) == "sleeping" and after(1) == OFF
    asleep[0] = False
    assert after(1) == "idle"
    asleep[0] = True
    assert after(1) == "sleeping"


def test_a_low_battery_comes_before_everything():
    now, asleep, low = [100.0], [True], [False]
    feelings = Feelings(lambda: asleep[0], lambda: now[0], lambda: low[0])
    feelings.now()
    now[0] += OFF_AFTER_S
    assert feelings.now() == OFF
    low[0] = True
    assert feelings.now() == LOW  # also at night, with the screen off
    feelings.react("flying")
    assert feelings.now() == LOW
    feelings.talk(True, "thinking")
    assert feelings.now() == LOW_TALKING  # green, because sound leaves Rusty
    now[0] += AWAKE_S
    assert feelings.now() == LOW
    low[0] = False
    assert feelings.now() == "sleeping"  # and the 20 minutes start again


class FakeLight:
    def __init__(self, screen):
        self.screen, self.switched = screen, []

    def switch(self, on):
        """Notes what the screen shows when the light changes."""
        if not self.switched or self.switched[-1][0] != on:
            self.switched.append((on, self.screen.read_bytes().strip(b".\0").decode()))

    def close(self):
        pass


def test_the_light_goes_off_on_a_black_picture_and_on_with_the_eyes(screen, eyes):
    feelings, light = Feelings(), FakeLight(screen)
    wanted = ["idle"]
    feelings.now = lambda: wanted[0]
    shows = display.Display(str(screen), feelings, light, screen.parent / "system")
    shows.start()
    try:
        wait_for(lambda: light.switched == [(True, "idle")])
        wanted[0] = OFF
        wait_for(lambda: light.switched[1:] == [(False, "")])
        wanted[0] = "listening"
        feelings.changed.set()
        wait_for(lambda: len(light.switched) == 3)
        assert light.switched[2][0] and light.switched[2][1] != ""
        wait_for(lambda: screen.read_bytes().rstrip(b".") == b"listening")
    finally:
        shows.stop()


def test_a_missing_pin_is_told_once(tmp_path, caplog):
    for chip in (str(tmp_path / "gpiochip0"), "/dev/null"):
        caplog.clear()
        light = Light(chip)
        light.switch(True)
        light.switch(False)
        light.close()
        assert caplog.text.count("can't switch") == 1


# Which picture comes next

def play(rusty: Face, start: float, seconds: float, wanted: str = IDLE) -> list[str]:
    now, shown = start, []
    while now < start + seconds:
        shown.append(rusty.next(now, wanted).decode())
        now += rusty.wait
    return shown


def test_blinks_and_rests_in_between():
    shown = play(Face(CLIPS, lambda low, high: high), 100, 13.5)
    assert shown.count("idle closing 2") == 2
    assert len(shown) < 13.5 + 2 * 6 + 5  # once a second, except for the two blinks
    assert shown[-1] == "idle 0"


def test_looks_around_now_and_then():
    shown = play(Face(CLIPS, lambda low, high: low), 100, 2.5 + 8 / FPS)
    assert list(dict.fromkeys(s for s in shown if GLANCE in s)) == [f"glance {i}" for i in range(6)]
    assert shown[-1] == "idle 0"


def test_changes_behind_closed_lids():
    rusty = Face(CLIPS)
    play(rusty, 100, 1)
    assert play(rusty, 101, 0.7, "thinking")[:8] == [
        "idle closing 0", "idle closing 1", "idle closing 2", "thinking closing 1", "thinking closing 0",
        "thinking 0", "thinking 1", "thinking 2"]


def test_a_shock_comes_at_once():
    rusty = Face(CLIPS)
    play(rusty, 100, 1)
    assert play(rusty, 101, 0.1, "flying")[0] == "flying 0"
    assert play(rusty, 102, 1, "interrupted")[-1] == "interrupted 3"  # it stays at its end


def test_repeats_a_movement_and_does_not_blink_asleep():
    shown = play(Face(CLIPS), 100, 30, "sleeping")
    assert shown.count("sleeping 5") > 60 and shown.count("sleeping closing 0") == 1


def test_an_unknown_expression_is_idle():
    assert "idle 0" in play(Face(CLIPS), 100, 2, "angry")
