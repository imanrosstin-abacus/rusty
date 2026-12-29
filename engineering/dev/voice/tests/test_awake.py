import json
import queue
import time

import httpx
import pytest

from rusty_voice import awake
from rusty_voice.awake import Awake


@pytest.fixture
def told(monkeypatch):
    monkeypatch.setattr(awake, "REPEAT_S", 0.05)
    return queue.Queue()


def display(told, status=204):
    def answer(request: httpx.Request) -> httpx.Response:
        assert (request.method, request.url.path) == ("PUT", "/talking")
        told.put(json.loads(request.content))
        return httpx.Response(status)

    return Awake("http://pi", httpx.MockTransport(answer))


def test_tells_it_again_and_again_until_the_end(told):
    with display(told):
        assert [told.get(timeout=2) for _ in range(3)] == [{"awake": True, "face": "listening"}] * 3
    while told.get(timeout=2)["awake"]:
        pass
    time.sleep(0.2)
    assert told.empty()


def test_the_end_is_told_after_an_error_too(told):
    with pytest.raises(RuntimeError), display(told):
        raise RuntimeError
    while told.get(timeout=2)["awake"]:
        pass


def test_a_missing_display_disturbs_nothing(told, caplog):
    rusty = display(told, status=404)
    with rusty:
        [told.get(timeout=2) for _ in range(4)]
    while told.get(timeout=2)["awake"]:
        pass
    assert caplog.text.count("can't show") == 1


def test_the_face_changes_at_the_first_sound(told):
    def next_face(before):
        while (now := told.get(timeout=2)["face"]) == before:
            pass
        return now

    with display(told) as rusty:
        rusty.show("thinking")
        assert next_face("listening") == "thinking" and told.get(timeout=2)["face"] == "thinking"  # repeated
        rusty.show("thinking", then="in-love")
        rusty.speaks()
        rusty.speaks()
        assert next_face("thinking") == "in-love"
        rusty.show("listening")
        rusty.speaks()  # nothing was announced
        assert next_face("in-love") == "listening" and told.get(timeout=2)["face"] == "listening"


def test_no_face_outside_of_a_conversation(told):
    rusty = display(told)
    rusty.show("interrupted")
    rusty.speaks()
    time.sleep(0.1)
    assert told.empty()
