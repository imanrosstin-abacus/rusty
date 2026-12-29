import time

import pytest
from fastapi.testclient import TestClient


from app.drive import FRESH_S, LOCKED_S, MOVES, TRIES, TURN_S, Driver, Pin, Wheels
from app.main import app
from app.simulator import SimulatedPort

PIN = "123456"


@pytest.fixture
def world():
    """Wheels with a clock that the test moves, and without their thread."""

    class World:
        now = 100.0
        listens = True

        def __init__(self):
            self.sent = []
            self.wheels = Wheels(self.send, lambda: self.now)
            self.driver = self.someone()

        def send(self, left, right):
            self.sent.append((left, right))
            return self.listens

        def someone(self):
            driver = Driver()
            self.wheels.drive(driver, 0, 0)  # as a page does when it opens
            return driver

        def after(self, seconds):
            """What was sent last, after this time. None if nothing was."""
            self.now += seconds
            self.sent.clear()
            self.wheels.step()
            return self.sent[-1] if self.sent else None

    return World()


def test_repeats_a_command_only_while_it_is_fresh(world):
    assert world.wheels.drive(world.driver, 50, -50) == "ok"
    assert world.after(0) == (50, -50) and world.after(0.29) == (50, -50)
    assert world.after(0.02) == (0, 0)
    assert world.after(10) is None  # nothing to say while standing


def test_letting_go_stops_at_once(world):
    world.wheels.drive(world.driver, 50, 50)
    assert world.wheels.drive(world.driver, 0, 0) == "ok"
    assert world.after(0) == (0, 0)


def test_only_one_drives(world):
    other = world.someone()
    world.wheels.drive(world.driver, 50, 50)
    assert world.wheels.drive(other, -50, -50) == "busy" and world.wheels.drive(other, 0, 0) == "busy"
    world.wheels.leave(other)
    assert world.after(0) == (50, 50)
    world.now += TURN_S
    assert world.wheels.drive(other, -50, -50) == "ok"
    assert world.wheels.drive(world.driver, 50, 50) == "busy"


def test_after_a_stop_everyone_must_let_go_first(world):
    other = world.someone()
    world.wheels.drive(world.driver, 50, 50)
    world.wheels.stop()
    for who in (world.driver, other):
        assert world.wheels.drive(who, 50, 50) == "stopped"
    assert world.after(0) == (0, 0)
    assert world.wheels.drive(world.driver, 0, 0) == "ok" and world.wheels.drive(world.driver, 50, 50) == "ok"


def test_a_page_that_opens_with_a_pressed_button_does_not_drive(world):
    assert world.wheels.drive(Driver(), 50, 50) == "stopped"


def test_a_closed_page_stops(world):
    world.wheels.drive(world.driver, 50, 50)
    world.wheels.leave(world.driver)
    assert world.after(0) == (0, 0)
    assert world.wheels.drive(world.someone(), 50, 50) == "ok"


def test_does_not_go_on_when_the_esp32_is_back(world):
    world.listens = False
    world.wheels.drive(world.driver, 50, 50)
    world.after(0)
    world.listens = True
    assert world.wheels.drive(world.driver, 50, 50) == "stopped"
    assert world.after(0) == (0, 0)


def test_pin():
    now = [0.0]
    pin = Pin(PIN, lambda: now[0])
    assert pin.check(PIN, "a") == "ok"
    assert [pin.check("000000", "a") for _ in range(TRIES)] == ["wrong pin"] * TRIES
    assert pin.check(PIN, "a") == "wait" and pin.check(PIN, "b") == "ok"
    now[0] += LOCKED_S
    assert pin.check(PIN, "a") == "ok"


@pytest.mark.parametrize("unusable", ["", "12345", "abcdef", "12 3456"])
def test_without_a_good_pin_nobody_drives(unusable, caplog):
    assert Pin(unusable).check(unusable, "a") == "no pin"
    assert unusable == "" or unusable not in caplog.text


# The whole way, with the simulated ESP32

@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.setenv("ESP32_SIMULATED", "1")
    monkeypatch.delenv("ESP32_PORT", raising=False)
    monkeypatch.setenv("DRIVE_PIN", PIN)
    with TestClient(app) as client:
        wait_for(lambda: app.state.reader.wheels)
        yield client


def wait_for(condition, seconds=2.0):
    end = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < end, "timed out"
        time.sleep(0.005)


def ask(page, **message):
    page.send_json(message)
    return page.receive_json()


def turning():
    return app.state.reader.wheels["left"], app.state.reader.wheels["right"]


def open_page(page):
    assert ask(page, pin=PIN) == {"state": "ok"}
    assert ask(page, left=0, right=0)["state"] == "ok"


def test_drives_and_stops_in_silence(client):
    with client.websocket_connect("/drive/control") as page:
        open_page(page)
        for _ in range(5):
            assert ask(page, left=40, right=-40)["state"] == "ok"
            time.sleep(0.1)
        assert turning() == (40, -40)
        started = time.monotonic()
        wait_for(lambda: turning() == (0, 0))
        assert time.monotonic() - started < 0.5


def test_a_lost_page_and_the_stop_button(client):
    with client.websocket_connect("/drive/control") as page:
        open_page(page)
        ask(page, left=100, right=100)
        wait_for(lambda: turning() == (100, 100), 0.25)
        assert client.post("/drive/stop").status_code == 204
        wait_for(lambda: turning() == (0, 0), 0.25)
        assert ask(page, left=100, right=100)["state"] == "stopped"
        ask(page, left=0, right=0)
        ask(page, left=100, right=100)
        wait_for(lambda: turning() == (100, 100), 0.25)
    wait_for(lambda: turning() == (0, 0), 0.25)


def test_nothing_moves_without_the_pin(client):
    with client.websocket_connect("/drive/control") as page:
        assert ask(page, left=50, right=50) == {"state": "not understood"}
        assert ask(page, pin="000000") == {"state": "wrong pin"}
        assert ask(page, left=50, right=50) == {"state": "not understood"}
        time.sleep(0.1)
        assert turning() == (0, 0)


@pytest.mark.parametrize("wrong", [{"left": 101, "right": 0}, {"left": 5.5, "right": 0}, {"left": "50", "right": 0}, {"left": 50}])
def test_a_wrong_command_stops(client, wrong):
    with client.websocket_connect("/drive/control") as page:
        open_page(page)
        ask(page, left=50, right=50)
        wait_for(lambda: turning() == (50, 50), 0.25)
        assert ask(page, **wrong) == {"state": "not understood"}
        wait_for(lambda: turning() == (0, 0), 0.25)


def test_tells_when_the_esp32_is_missing_or_not_ready(client):
    with client.websocket_connect("/drive/control") as page:
        open_page(page)
        wheels, app.state.reader.wheels = app.state.reader.wheels, None
        assert ask(page, left=50, right=50)["state"] == "not ready"
        app.state.reader.connected = False
        assert ask(page, left=50, right=50)["state"] == "no esp32"
        app.state.reader.wheels, app.state.reader.connected = wheels, True
        assert ask(page, left=50, right=50)["state"] == "stopped"  # it must let go first


def test_the_rest_works_while_someone_drives(client):
    with client.websocket_connect("/drive/control") as page:
        open_page(page)
        ask(page, left=50, right=50)
        assert client.get("/health").json()["esp32"] == "simulated"
        assert client.get("/surroundings").status_code == 200


def test_the_simulated_esp32_stops_like_the_real_one():
    port, heard = SimulatedPort(), []

    def hear(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            line = port.readline()
            if b'"drive"' in line:
                heard.append(line)

    port.write(b'{"type":"drive","left":50,"right":50}\n')
    hear(0.5)
    port.write(b'{"type":"drive","left":50,"right":50}\n')
    port.write(b'{"type":"drive","left":101,"right":50}\n')
    hear(0.05)
    assert [b"start" in heard[0], b"50" in heard[1], b"no command" in heard[2], b"50" in heard[3], b"broken line" in heard[4]] == [True] * 5


def test_the_page(client):
    page = client.get("/drive")
    assert page.headers["content-type"].startswith("text/html") and "/drive/control" in page.text


# Spoken commands

@pytest.mark.parametrize("name", MOVES)
def test_a_spoken_command_ends_by_itself(world, name):
    *speeds, seconds = MOVES[name]
    voice = Driver()
    assert world.wheels.move(voice, name) == "ok"
    assert world.after(0) == tuple(speeds) and world.after(seconds - 0.01) == tuple(speeds)
    assert world.after(0.02) == (0, 0) and world.after(5) is None


def test_a_new_spoken_command_replaces_the_old_one(world):
    voice = Driver()
    world.wheels.move(voice, "move_forward")
    world.after(1)
    assert world.wheels.move(voice, "turn_left") == "ok"
    assert world.after(MOVES["turn_left"][2] - 0.01) == MOVES["turn_left"][:2] and world.after(0.02) == (0, 0)


def test_the_voice_and_a_page_take_turns(world):
    voice = Driver()
    world.wheels.drive(world.driver, 50, 50)
    assert world.wheels.move(voice, "move_back") == "busy" and world.after(0) == (50, 50)
    world.now += TURN_S
    assert world.wheels.move(voice, "move_back") == "ok"
    world.now += MOVES["move_back"][2] + TURN_S - FRESH_S - 0.1
    assert world.wheels.drive(world.driver, 50, 50) == "busy"
    world.now += 0.2
    assert world.wheels.drive(world.driver, 50, 50) == "ok"


def spoken(client, name, pin=PIN):
    return client.post("/drive/move", json={"name": name, "pin": pin})


def test_a_spoken_command_and_a_stop(client):
    assert spoken(client, "turn_right").json() == {"state": "ok", "seconds": MOVES["turn_right"][2]}
    wait_for(lambda: turning() == MOVES["turn_right"][:2], 0.25)
    client.post("/drive/stop")
    wait_for(lambda: turning() == (0, 0), 0.25)
    assert spoken(client, "move_forward").json()["state"] == "ok"  # it doesn't need to let go first


def test_what_does_not_move_rusty(client):
    assert spoken(client, "move_forward", "000000").json() == {"state": "wrong pin", "seconds": 0}
    assert spoken(client, "explode").status_code == 422
    assert client.post("/drive/move", json={"name": "move_forward"}).status_code == 422
    app.state.reader.wheels = None
    assert spoken(client, "move_forward").json()["state"] == "not ready"
    time.sleep(0.1)
    assert app.state.wheels._speeds == (0, 0)
