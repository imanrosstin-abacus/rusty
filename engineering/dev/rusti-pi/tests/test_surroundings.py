import json
import time

import pytest

from app.sensors import SENSORS, Reading
from app.store import Store
from app.surroundings import Settings, Surroundings

NOW = 1_800_000_000.0


@pytest.fixture
def make(tmp_path, monkeypatch):
    """Makes the summary at NOW, from (sensor, value, seconds ago). All of it is also stored."""
    monkeypatch.setattr(time, "time", lambda: NOW)

    def summary(*readings, settings=Settings(), stored=()):
        store = Store(tmp_path / "x.db")
        as_readings = [
            [Reading(s, v, SENSORS[s][0], None if v is not None else "no answer", NOW - ago)
             for s, v, ago in group]
            for group in (stored, readings)
        ]
        for r in as_readings[0] + as_readings[1]:
            store.add(r)
        store.write()
        s = Surroundings(store, settings)
        s.load()
        for r in as_readings[1]:
            s.add(r)
        return s.summary()

    return summary


FRESH = [("temperature", 18, 5), ("humidity", 41, 5), ("light", 4000, 5), ("tilt", 1, 5),
         ("motion", 1, 12), ("motion", 0, 5)]


def test_every_fact(make):
    s = make(*FRESH, stored=[("temperature", 21, 1900)])
    assert {k: v for k, v in s.items() if k != "time"} == {
        "temperature_c": 18, "temperature_change_30min_c": -3, "humidity_pct": 41,
        "light": "dark", "last_motion_s": 12, "being_held": False}
    assert len(json.dumps(s)) < 300  # about 100 tokens


def test_nothing_known(make):
    s = make()
    del s["time"]
    assert set(s.values()) == {"unknown"}


def test_old_values_are_unknown(make):
    s = make(*[(sensor, value, 61) for sensor, value, _ in FRESH])
    del s["time"]
    assert set(s.values()) == {"unknown"}


def test_failed_sensor_is_unknown_and_the_rest_is_not(make):
    s = make(*FRESH, ("temperature", None, 1), stored=[("temperature", 21, 1900)])
    assert s["temperature_c"] == s["temperature_change_30min_c"] == "unknown"
    assert s["humidity_pct"] == 41


def test_light_and_tilt(make):
    s = make(("light", 1100, 1), ("tilt", 0, 1))
    assert s["light"] == "bright" and s["being_held"] is True


def test_settings(make):
    s = make(("light", 1100, 1), ("temperature", 20, 1),
             settings=Settings(dark_above=1000, temperature_correction=-1.6))
    assert s["light"] == "dark" and s["temperature_c"] == 18


@pytest.mark.parametrize("stored, change", [
    ([("temperature", 20, 1790)], "unknown"),  # less than 30 minutes
    ([("temperature", 20, 2101)], "unknown"),  # nothing around 30 minutes ago
    ([("temperature", None, 1900)], "unknown"),
    ([("temperature", 20, 1810), ("temperature", None, 1900), ("temperature", 21, 2000),
      ("temperature", 20, 2090)], -2),
    ([("temperature", 18, 1900)], 0),
])
def test_change(make, stored, change):
    assert make(("temperature", 18, 1), stored=stored)["temperature_change_30min_c"] == change


def test_last_motion(make):
    assert make(("motion", 0, 1))["last_motion_s"] == "none"
    assert make(("motion", None, 1), ("motion", None, 1))["last_motion_s"] == "unknown"
    assert make(("motion", 0, 1), stored=[("motion", 1, 5000), ("motion", 1, 4000)]) \
        ["last_motion_s"] == 4000  # from before a restart


def test_time_is_local(make, monkeypatch):
    monkeypatch.setenv("TZ", "America/Toronto")
    time.tzset()
    try:
        assert make()["time"] == "Fri 03:00"
    finally:
        monkeypatch.undo()
        time.tzset()


@pytest.mark.parametrize("light, moved, sleepy", [
    (4000, 301, True), (4000, 200, False), (100, 301, False), (None, 301, False), (4000, None, False)])
def test_dark_and_quiet(tmp_path, monkeypatch, light, moved, sleepy):
    monkeypatch.setattr(time, "time", lambda: NOW)
    s = Surroundings(Store(tmp_path / "x.db"), Settings())
    s.add(Reading("light", light, "", None, NOW - 5))
    if moved:
        s.add(Reading("motion", 1, "", None, NOW - moved))
    s.add(Reading("motion", 0, "", None, NOW - 5))
    assert s.dark_and_quiet() is sleepy
