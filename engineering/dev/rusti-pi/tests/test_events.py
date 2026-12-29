import time

import pytest

from app import events as events_module
from app.events import FRESH_S, Events, Latest
from app.sensors import Reading
from app.store import Store

NOW = 1_800_000_000.0


@pytest.fixture
def world(tmp_path, monkeypatch):
    """Events with a clock that the test moves."""

    class World:
        clock = 1000.0

        def __init__(self):
            self.said = []
            self.store = Store(tmp_path / "x.db")
            self.store.write()
            self.felt = []
            self.events = Events(self.store, self.said.append, self.felt.append)

        def tilt(self, *values, step=1):
            for value in values:
                self.clock += step
                self.events.add(Reading("tilt", value, "bool", None, NOW + self.clock))

        def temperature(self, *values):
            for value in values:
                self.clock += 10
                self.events.add(Reading("temperature", value, "C", None, NOW + self.clock))

        def half_an_hour_ago(self, value):
            for ago in (1850, 1900, 2000):
                self.store.add(Reading("temperature", value, "C", None, NOW + self.clock - ago))
            self.store.write()

    w = World()
    monkeypatch.setattr(events_module.time, "monotonic", lambda: w.clock)
    return w


def test_picked_up(world):
    world.tilt(1, 1, 0)
    assert world.said == ["picked up"]


def test_not_picked_up(world):
    world.tilt(0, 0, 1, 1)  # it starts tipped, and is put down
    assert not world.said


def test_unknown_time_in_between_is_no_event(world):
    world.tilt(1)
    world.tilt(0, step=61)
    assert not world.said


def test_one_sentence_in_ten_minutes_across_events(world):
    world.half_an_hour_ago(22)
    world.tilt(1, 0, 1, 0, 1, 0)
    world.temperature(18, 18, 18)
    assert len(world.said) == 1 and world.felt == ["picked up"] * 3 + ["temperature drop"]
    world.clock += 600
    world.tilt(1, 0)
    assert len(world.said) == 2


def test_temperature_drop_is_said_once(world):
    world.half_an_hour_ago(22)
    world.temperature(*[19] * 10)
    assert world.said == ["temperature drop"]


@pytest.mark.parametrize("values", [
    (22, 21, 20, 21, 20, 20),  # normal jumps, a slow change
    (22, 15, 22, 15, 15, 22),  # single wrong readings
    (18, 18),
])
def test_no_temperature_drop(world, values):
    world.half_an_hour_ago(22)
    world.temperature(*values)
    assert not world.said


def test_no_drop_without_history(world):
    world.temperature(25, 10, 10, 10, 10)
    assert not world.said


def test_new_drop_after_warming_up(world, monkeypatch):
    monkeypatch.setattr(events_module, "QUIET_S", 0)
    world.half_an_hour_ago(22)
    world.temperature(18, 18, 18, 22, 22, 22, 18, 18, 18)
    assert len(world.said) == 2


def test_failed_readings_and_database_do_not_matter(tmp_path):
    events = Events(Store(tmp_path / "missing" / "x.db"), print)
    events.add(Reading("tilt", None, "bool", "broken", NOW))
    for _ in range(5):
        events.add(Reading("temperature", 20, "C", None, NOW))


def test_an_event_is_given_once_and_only_while_fresh(world):
    latest = Latest()
    assert latest.take() is None
    latest.put("picked up")
    assert latest.take() == "picked up" and latest.take() is None
    latest.put("picked up")
    world.clock += FRESH_S
    assert latest.take() is None
