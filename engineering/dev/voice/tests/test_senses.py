import time
from datetime import datetime, timezone

import httpx

from rusty_voice.senses import Senses


def senses(answer):
    return Senses("http://rusty", httpx.MockTransport(answer))


def test_now():
    assert senses(lambda r: httpx.Response(200, json={"light": "dark"})).now() == {"light": "dark"}


def test_unreachable_is_a_problem_not_an_error():
    def answer(request):
        raise httpx.ConnectError("x")
    assert "unknown" in senses(answer).now()["problem"]
    assert "problem" in senses(answer).history("light", 1)
    assert "problem" in senses(lambda r: httpx.Response(503)).now()


def test_history_over_two_pages():
    now = time.time()
    data = [(now - 7000, 20), (now - 5000, None), (now - 3000, 24), (now - 10, 22)]

    def answer(request):
        since = float(request.url.params["since"])
        rows = [r for r in data if r[0] >= since]
        return httpx.Response(200, json={
            "unit": "C", "more": len(rows) > 2,
            "readings": [{"time": datetime.fromtimestamp(t, timezone.utc).isoformat(), "value": v}
                         for t, v in rows[:2]]})

    history = senses(answer).history("temperature", 2)
    assert (history["lowest"], history["highest"], history["average"]) == (20, 24, 22)
    assert [p["average"] for p in history["parts"]] == [20, 24, 22]
    assert "note" not in history
    assert history["parts"][0]["average"] == 20
    assert "117 minutes" in senses(answer).history("temperature", 12)["note"]


def test_no_history():
    empty = {"unit": "C", "more": False, "readings": []}
    assert "problem" in senses(lambda r: httpx.Response(200, json=empty)).history("light", 5)
