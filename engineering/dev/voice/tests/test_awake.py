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
        assert [told.get(timeout=2) for _ in range(3)] == [{"awake": True}] * 3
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


def test_thinking_is_told_once_and_repeated(told):
    with display(told) as rusty:
        told.get(timeout=2)
        rusty.think(True)
        rusty.think(True)
        while "thinking" not in (now := told.get(timeout=2)):
            pass
        assert now == told.get(timeout=2) == {"awake": True, "thinking": True}
        rusty.think(False)
        while now["thinking"]:
            now = told.get(timeout=2)
        assert told.get(timeout=2) == {"awake": True, "thinking": False}
