import time

import httpx
import pytest

from rusty_voice import fixed, news
from rusty_voice.news import FRESH_S, News, until


@pytest.fixture
def rusty(monkeypatch):
    """rusty-pi, which answers with these, one after the other. Then nothing happens any more."""
    monkeypatch.setattr(news, "AGAIN_S", 0.01)

    def rusty(*answers, clock=time.monotonic):
        answers = list(answers)

        def answer(request: httpx.Request) -> httpx.Response:
            assert request.url.path == "/event"
            if not answers:
                time.sleep(0.05)
                return httpx.Response(200, json={"event": None})
            return answers.pop(0)

        return News("http://pi", httpx.MockTransport(answer), clock)

    return rusty


def happened(event):
    return httpx.Response(200, json={"event": event})


def wait_for(check):
    end = time.monotonic() + 3
    while not check():
        assert time.monotonic() < end
        time.sleep(0.01)


def test_is_given_once(rusty):
    heard = rusty(happened("picked up"))
    wait_for(heard.waiting)
    assert heard.take() == "picked up"
    assert heard.take() is None and not heard.waiting()


def test_is_forgotten_during_a_conversation(rusty):
    now = [100.0]
    heard = rusty(happened("picked up"), clock=lambda: now[0])
    wait_for(heard.waiting)
    now[0] += FRESH_S
    assert not heard.waiting() and heard.take() is None


def test_errors_are_told_once(rusty, caplog):
    caplog.set_level("INFO")
    heard = rusty(httpx.Response(404), httpx.Response(200, text="?"), httpx.Response(500), happened("picked up"))
    wait_for(lambda: heard.waiting() and "hears again" in caplog.text)
    assert caplog.text.count("can't hear") == 1 and caplog.text.count("hears again") == 1


def test_waiting_for_the_wake_word_ends_when_something_happens():
    taken = []
    assert list(until(lambda: len(taken) == 2 or taken.append(1), iter("abcdef"))) == ["a", "b", "c"]


def test_every_event_has_fixed_sentences():
    assert set(fixed.EVENTS) == {"picked up", "temperature drop"}
    assert all(text in fixed.ALL for texts in fixed.EVENTS.values() for text in texts)
