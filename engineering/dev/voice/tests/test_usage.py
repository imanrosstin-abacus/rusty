import math
import time

import httpx
import numpy as np
import pytest

from rusty_voice.groq import Groq, GroqError
from rusty_voice.usage import Usage, table


@pytest.fixture
def make(tmp_path):
    def make(**limits):
        budget = tmp_path / "groq.env"
        budget.write_text("".join(f"GROQ_{name.upper()}_A_DAY={value}\n" for name, value in limits.items()))
        return Usage(tmp_path / "u.json", budget)
    return make


def test_numbers_survive_a_restart(make):
    make().add_speech(2)  # costs as much as 10 seconds
    make().add_tokens(1_000_000, 1_000_000, "openai/gpt-oss-20b")
    make().add_request("hear")
    assert make().today() == {"conversations": 0, "hear": 1, "think": 0, "speak": 0,
                              "dollars": pytest.approx(10 * 0.04 / 3600 + 0.53)}


def test_a_conversation_counts_with_its_first_request(make):
    usage = make()
    usage.new_conversation()
    assert usage.today()["conversations"] == 0
    usage.new_conversation()
    for kind in ("hear", "think", "speak"):
        usage.add_request(kind)
    assert usage.today()["conversations"] == 1


def test_new_day_starts_at_zero_and_the_old_one_stays(make, monkeypatch):
    usage = make(dollars=0.1)
    usage.add_tokens(1_000_000, 0, "openai/gpt-oss-20b")
    assert usage.used_up()
    monkeypatch.setattr(time, "strftime", lambda f: "2099-01-01")
    assert not usage.used_up()
    usage.add_request("think")
    assert len(usage.days()) == 2 and "2099-01-01" in table(usage, 1) and "2 days, together $0.170" in table(usage, 7)


def test_limits(make):
    assert make().limits() == (1, math.inf)
    usage = make(requests=2)
    usage.add_request("hear")
    assert not usage.used_up()
    usage.add_request("think")
    assert usage.used_up() and "limit is reached" in table(usage, 1)
    assert not make(requests=3).used_up()  # a higher limit works at once, also for the running program
    assert make(dollars=0).used_up()


@pytest.mark.parametrize("wrong", ["ten", "-1", "nan", "1,5"])
def test_a_wrong_limit_sends_nothing(make, wrong):
    assert make(dollars=wrong).used_up() and make(requests=wrong).used_up()


def test_damaged_and_old_files(make, tmp_path):
    (tmp_path / "u.json").write_text('{"day": ')
    assert make().today()["dollars"] == 0 and (tmp_path / "u.damaged").exists()
    (tmp_path / "u.json").write_text('{"day": "2026-12-27", "requests": 12, "dollars": 0.5}')
    assert make().days()["2026-12-27"] == {"conversations": 0, "hear": 0, "think": 12, "speak": 0, "dollars": 0.5}


def test_nothing_is_sent_when_it_is_used_up(tmp_path):
    requests = []

    def answer(request):
        requests.append(request)
        return httpx.Response(200, json={"usage": {"prompt_tokens": 9_000_000}})

    groq = Groq("k", httpx.MockTransport(answer), Usage(tmp_path / "u.json", tmp_path / "groq.env"))
    groq.chat(model="x")
    with pytest.raises(GroqError) as e:
        groq.chat(model="x")
    assert "budget" in e.value.spoken
    with pytest.raises(GroqError):
        groq.transcribe(np.zeros(16000, np.int16), 16000)
    assert len(requests) == 1


def test_groq_blocks_at_its_own_limit(tmp_path):
    blocked = httpx.Response(400, json={"error": {"code": "blocked_api_access"}})
    with pytest.raises(GroqError) as e:
        Groq("k", httpx.MockTransport(lambda request: blocked)).chat(model="x")
    assert "budget" in e.value.spoken
