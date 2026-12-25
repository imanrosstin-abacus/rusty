import time

import httpx
import numpy as np
import pytest

from rusty_voice.groq import Groq, GroqError
from rusty_voice.usage import Usage


def test_cost_survives_a_restart(tmp_path):
    file = tmp_path / "u.json"
    Usage(file).add_speech(2)  # costs as much as 10 seconds
    Usage(file).add_tokens(1_000_000, 1_000_000)
    assert Usage(file).today()["dollars"] == pytest.approx(10 * 0.04 / 3600 + 0.53)
    assert Usage(file).today()["requests"] == 2


def test_new_day_starts_at_zero(tmp_path, monkeypatch):
    usage = Usage(tmp_path / "u.json", limit=0.1)
    usage.add_tokens(1_000_000, 0)
    assert usage.used_up()
    monkeypatch.setattr(time, "strftime", lambda f: "2099-01-01")
    assert not usage.used_up()


def test_damaged_file(tmp_path):
    (tmp_path / "u.json").write_text('{"day": ')
    assert Usage(tmp_path / "u.json").today()["dollars"] == 0


def test_nothing_is_sent_when_it_is_used_up(tmp_path):
    requests = []

    def answer(request):
        requests.append(request)
        return httpx.Response(200, json={"usage": {"prompt_tokens": 9_000_000}})

    groq = Groq("k", httpx.MockTransport(answer), Usage(tmp_path / "u.json"))
    groq.chat(model="x")
    with pytest.raises(GroqError) as e:
        groq.chat(model="x")
    assert "budget" in e.value.spoken
    with pytest.raises(GroqError):
        groq.transcribe(np.zeros(16000, np.int16), 16000)
    assert len(requests) == 1
