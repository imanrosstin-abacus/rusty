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
        told.put(json.loads(request.content)["awake"])
        return httpx.Response(status)

    return Awake("http://pi", httpx.MockTransport(answer))


def test_tells_it_again_and_again_until_the_end(told):
    with display(told):
        assert [told.get(timeout=2) for _ in range(3)] == [True] * 3
    while told.get(timeout=2):
        pass
    time.sleep(0.2)
    assert told.empty()


def test_the_end_is_told_after_an_error_too(told):
    with pytest.raises(RuntimeError), display(told):
        raise RuntimeError
    while told.get(timeout=2):
        pass


def test_a_missing_display_disturbs_nothing(told, caplog):
    rusty = display(told, status=404)
    with rusty:
        [told.get(timeout=2) for _ in range(4)]
    while told.get(timeout=2):
        pass
    assert caplog.text.count("can't show") == 1
