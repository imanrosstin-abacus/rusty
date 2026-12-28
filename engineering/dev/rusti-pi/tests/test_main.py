import threading
import time
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import app
from app.sensors import Reading
from app.store import Store


@pytest.fixture(autouse=True)
def settings(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.delenv("ESP32_PORT", raising=False)
    monkeypatch.delenv("ESP32_SIMULATED", raising=False)
    return monkeypatch


def health() -> dict:
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        return response.json()


def test_simulation_is_off_by_default():
    assert health()["esp32"] == "not set up"


def test_starts_without_the_esp32(settings, tmp_path):
    settings.setenv("ESP32_PORT", str(tmp_path / "missing"))
    assert health()["status"] == "ok"
    assert health()["esp32"] == "disconnected"


def test_simulation_is_visible(settings):
    settings.setenv("ESP32_SIMULATED", "1")
    assert health()["esp32"] == "simulated"


def test_port_and_simulation_together_are_refused(settings):
    settings.setenv("ESP32_SIMULATED", "1")
    settings.setenv("ESP32_PORT", "/dev/ttyUSB0")
    with pytest.raises(ValueError):
        health()


# Stored readings

@pytest.fixture
def client(tmp_path):
    """A server that finds readings from an earlier run: 20 to 24 degrees, 10 minutes apart."""
    store = Store(tmp_path / "rusty.db")
    for i in range(5):
        store.add(Reading("temperature", 20 + i, "C", None, time.time() - 5700 + i * 600))
    store.add(Reading("humidity", None, "%", "no answer", time.time() - 60))
    store.write()
    with TestClient(app) as client:
        yield client


def values(response) -> list:
    assert response.status_code == 200, response.text
    return [r["value"] for r in response.json()["readings"]]


def test_readings_since(client):
    assert values(client.get("/readings?sensor=temperature")) == [24]  # the last hour
    assert values(client.get("/readings?sensor=temperature&since=2020-01-01T00:00:00Z")) == \
        [20, 21, 22, 23, 24]


def test_failed_reading_says_why(client):
    (reading,) = client.get("/readings?sensor=humidity").json()["readings"]
    assert reading["value"] is None and reading["error"] == "no answer"


def test_limit_and_continuing(client):
    url = "/readings?sensor=temperature&limit=3&since="
    first = client.get(url + "2020-01-01T00:00:00Z").json()
    assert [r["value"] for r in first["readings"]] == [20, 21, 22] and first["more"]
    last = datetime.fromisoformat(first["readings"][-1]["time"]).timestamp()
    second = client.get(url + str(last + 1)).json()
    assert [r["value"] for r in second["readings"]] == [23, 24] and not second["more"]


@pytest.mark.parametrize("query, problem", [
    ("sensor=pressure", "temperature"), ("", "sensor"), ("sensor=light&limit=0", "limit"),
    ("sensor=light&limit=10001", "limit"), ("sensor=light&since=yesterday", "since"),
    ("sensor=light&since=2026-12-25T10:00:00", "timezone"),
])
def test_wrong_questions_are_refused(client, query, problem):
    response = client.get("/readings?" + query)
    assert response.status_code == 422 and problem in response.text


def test_unusable_database_does_not_stop_the_server(settings, tmp_path):
    settings.setenv("DATABASE", str(tmp_path / "missing" / "rusty.db"))
    with TestClient(app) as client:
        assert client.get("/health").json()["storage"] == "failing"
        assert client.get("/readings?sensor=light").status_code == 503


def test_invented_readings_go_to_their_own_database(settings, tmp_path):
    settings.setenv("ESP32_SIMULATED", "1")
    assert health()["storage"] == "ok"
    assert [f.name for f in tmp_path.iterdir()] == ["simulated-rusty.db"]


def test_surroundings_without_the_esp32(client):
    summary = client.get("/surroundings").json()
    assert summary.pop("time")
    assert set(summary.values()) == {"unknown"}


def test_event_is_answered_as_soon_as_it_happens(client):
    assert client.get("/event", params={"wait": 0.1}).json() == {"event": None}
    threading.Timer(0.3, app.state.latest.put, ["picked up"]).start()
    started = time.monotonic()
    assert client.get("/event", params={"wait": 20}).json() == {"event": "picked up"}
    assert time.monotonic() - started < 5
    assert client.get("/event", params={"wait": 100}).status_code == 422


def test_a_cold_room_is_no_reason_to_wake_anyone(settings, monkeypatch):
    tell = []
    monkeypatch.setattr(main, "Events", lambda store, said, felt: tell.append(said))
    for asleep, event, told in ((True, "temperature drop", None), (True, "picked up", "picked up"),
                                (False, "temperature drop", "temperature drop")):
        monkeypatch.setattr(main.Surroundings, "dark_and_quiet", lambda self, asleep=asleep: asleep)
        with TestClient(app) as client:
            tell[-1](event)
            assert client.get("/event", params={"wait": 0.1}).json() == {"event": told}
