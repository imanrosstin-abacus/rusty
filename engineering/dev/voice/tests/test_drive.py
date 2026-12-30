import json
import time

import httpx
import pytest

from rusty_voice import fixed
from rusty_voice.drive import MOVES, Drive


@pytest.fixture
def make(tmp_path, monkeypatch):
    monkeypatch.delenv("DRIVE_PIN", raising=False)
    file = tmp_path / "drive.env"
    file.write_text("DRIVE_PIN=123456\n")

    def make(answer):
        asked = []

        def handle(request):
            asked.append((request.url.path, json.loads(request.content or "null")))
            if isinstance(answer, Exception):
                raise answer
            return answer if request.url.path == "/drive/move" else httpx.Response(204)

        return Drive(transport=httpx.MockTransport(handle), pin_file=file), asked
    return make


def state(name, seconds=0):
    return httpx.Response(200, json={"state": name, "seconds": seconds})


@pytest.mark.parametrize("name", MOVES)
def test_moves(make, name):
    drive, asked = make(state("ok", 1.5))
    assert drive.carry_out(name) == MOVES[name]
    assert asked == [("/drive/move", {"name": name, "pin": "123456"})]
    assert 1 < drive.remaining() <= 1.5
    drive.stop()
    assert drive.remaining() == 0


@pytest.mark.parametrize("why, said", [
    ("no pin", fixed.CANT_DRIVE), ("busy", fixed.BUSY), ("stopped", fixed.STANDING),
    ("low battery", fixed.LOW_BATTERY), ("charging", fixed.CHARGING),
    ("no esp32", fixed.NO_WHEELS), ("not ready", fixed.NO_WHEELS), ("wrong pin", fixed.NO_WHEELS)])
def test_says_only_what_it_does(make, why, said):
    drive, _ = make(state(why))
    assert drive.carry_out("move_forward") == said and drive.remaining() == 0


@pytest.mark.parametrize("answer", [
    httpx.ConnectError("x"), httpx.Response(500), httpx.Response(200, text="?"), httpx.Response(200, json=[])])
def test_without_a_clear_answer_it_stops(make, answer, caplog):
    drive, asked = make(answer)
    assert drive.carry_out("turn_left") == fixed.NO_WHEELS
    end = time.monotonic() + 1
    while len(asked) < 2 and time.monotonic() < end:
        time.sleep(0.01)
    assert asked[1][0] == "/drive/stop" and "123456" not in caplog.text


def test_stop_and_come(make):
    drive, asked = make(state("ok"))
    assert drive.carry_out("stop") == fixed.STANDING and asked == [("/drive/stop", None)]
    assert drive.carry_out("come_closer") == fixed.CANT_COME
    assert drive.carry_out("go_to_place") == fixed.CANT_FIND and len(asked) == 1
    assert make(httpx.ConnectError("x"))[0].carry_out("stop") == fixed.NO_WHEELS
