import json
import logging
import time
from types import SimpleNamespace

import pytest

from app import sensors
from app.sensors import Reading, SensorReader, parse
from app.simulator import SimulatedPort


def line(**message) -> bytes:
    return json.dumps(message).encode() + b"\r\n"


def reading(sensor="temperature", value=21, unit="C", **extra) -> bytes:
    return line(type="reading", sensor=sensor, value=value, unit=unit, **extra)


class FakePort:
    """Gives its lines one by one, then raises the error, or stays silent without one."""

    def __init__(self, *lines, error=None):
        self.lines, self.error, self.closed = list(lines), error, False

    def readline(self, size=-1, /):
        if self.lines:
            return self.lines.pop(0)
        if self.error:
            raise self.error
        time.sleep(0.01)
        return b""

    def close(self):
        self.closed = True


def wait_for(condition):
    end = time.monotonic() + 3
    while not condition():
        assert time.monotonic() < end, "timed out"
        time.sleep(0.01)


@pytest.fixture
def run(monkeypatch):
    """Starts a reader that gets these ports in turn. An exception in the list is a failed attempt."""
    monkeypatch.setattr(sensors, "RETRY_S", 0.01)
    readers = []

    def start(*attempts):
        attempts = list(attempts)

        def open_port():
            attempt = attempts.pop(0) if len(attempts) > 1 else attempts[0]
            if isinstance(attempt, Exception):
                raise attempt
            return attempt

        readers.append(SensorReader(open_port, lambda reading: None))
        readers[-1].start()
        return readers[-1]

    yield start
    for r in readers:
        r.stop()
        assert not r._thread.is_alive()


# Parsing

@pytest.mark.parametrize("sensor, value, unit", [
    ("temperature", 21, "C"), ("temperature", -5, "C"), ("humidity", 37, "%"),
    ("light", 0, "raw"), ("light", 4095, "raw"), ("tilt", 1, "bool"), ("motion", 0, "bool"),
])
def test_good_reading(sensor, value, unit):
    assert parse(reading(sensor, value, unit), 5.0) == Reading(sensor, value, unit, None, 5.0)


def test_failed_sensor_has_no_value():
    assert parse(reading(value=None, error="no answer"), 5.0) == \
        Reading("temperature", None, "C", "no answer", 5.0)


def test_other_types_pass():
    assert parse(line(type="heartbeat", uptime_ms=10), 0)["type"] == "heartbeat"


@pytest.mark.parametrize("broken", [
    b"ets Jul 29 2019 12:21:46\r\n", b"\xff\xfe\x00\n", b"\r\n", b'{"type":"read',
    b"[" * 1000, b"[]\n", b"5\n", b"{}\n", line(type=3),
    reading(sensor="pressure"), reading(sensor=["light"]), reading(unit="F"),
    reading(value="21"), reading(value=True), reading(value=200), reading(value=float("nan")),
    reading("light", 4096, "raw"), reading("tilt", 2, "bool"),
    line(type="reading", sensor="light", unit="raw"),
])
def test_broken_line_is_refused(broken):
    with pytest.raises(ValueError):
        parse(broken, 0)


# Reading in the background

def test_keeps_the_latest_of_every_sensor(run):
    before = time.time()
    r = run(FakePort(
        reading(value=20), reading("humidity", 40, "%"), reading("light", 9, "raw"),
        reading("tilt", 1, "bool"), reading("motion", 0, "bool"), reading(value=22)))
    wait_for(lambda: len(r.latest) == 5 and r.latest["temperature"].value == 22)
    assert all(before <= x.time <= time.time() for x in r.latest.values())


def test_broken_lines_are_logged_and_skipped(run, caplog):
    r = run(FakePort(reading(value=20), b"garbage\n", reading(value=23)))
    wait_for(lambda: "temperature" in r.latest and r.latest["temperature"].value == 23)
    assert "garbage" in caplog.text


def test_line_in_parts_is_joined(run, caplog):
    whole = reading("light", 1350, "raw")
    r = run(FakePort(reading(), whole[:20], b"", whole[20:]))
    wait_for(lambda: "light" in r.latest)
    assert r.latest["light"].value == 1350
    assert "skipped" not in caplog.text


def test_half_first_line_is_not_logged(run, caplog):
    r = run(FakePort(b'nit":"C"}\r\n', reading()))
    wait_for(lambda: r.latest)
    assert "skipped" not in caplog.text


def test_many_broken_lines_do_not_flood_the_log(run, caplog):
    r = run(FakePort(*[b"garbage\n"] * 500, b"x" * 1500 + b"\n", reading()))
    wait_for(lambda: r.latest)
    assert caplog.text.count("skipped a line") == sensors.MAX_SKIPPED


def test_failure_replaces_the_old_value(run):
    r = run(FakePort(reading(value=20), reading(value=None, error="no answer")))
    wait_for(lambda: "temperature" in r.latest and r.latest["temperature"].value is None)


def test_missing_esp32_is_logged_once_and_found_later(run, caplog):
    missing = OSError("no such port")
    r = run(missing, missing, missing, FakePort(reading()))
    wait_for(lambda: r.latest)
    assert r.connected
    assert caplog.text.count("no such port") == 1


def test_reconnects_after_unplugging(run):
    first = FakePort(reading(value=20), error=OSError("unplugged"))
    r = run(first, OSError("gone"), FakePort(reading(value=25)))
    wait_for(lambda: "temperature" in r.latest and r.latest["temperature"].value == 25)
    assert first.closed


def test_silent_port_is_opened_again(run, monkeypatch):
    monkeypatch.setattr(sensors, "SILENCE_S", 0.05)
    silent = FakePort()
    r = run(silent, FakePort(reading()))
    wait_for(lambda: r.latest)
    assert silent.closed


def test_normal_log_shows_only_what_is_new(run, caplog):
    caplog.set_level(logging.INFO, "rusty")
    r = run(FakePort(reading(value=20), reading(value=21), reading(value=22)))
    wait_for(lambda: "temperature" in r.latest and r.latest["temperature"].value == 22)
    assert caplog.text.count("temperature:") == 1


# The simulated ESP32

def test_simulator_sends_valid_lines_for_every_sensor():
    port = SimulatedPort()
    for t in range(1, 1300):
        port._tick(t)
    messages = [parse(x, 0) for x in port._lines]
    readings = [m for m in messages if isinstance(m, Reading)]
    assert {r.sensor for r in readings} == set(sensors.SENSORS)
    motion = [r for r in readings if r.sensor == "motion"]
    assert motion[0].error == "warming up"
    for sensor in ("light", "tilt", "motion"):
        assert len({r.value for r in readings if r.sensor == sensor} - {None}) == 2


def test_port_can_be_a_pattern(tmp_path, monkeypatch):
    opened = []

    def serial(name, *_, **__):
        opened.append(name)
        return SimpleNamespace(reset_input_buffer=lambda: None, close=lambda: None)

    monkeypatch.setattr(sensors.serial, "Serial", serial)
    monkeypatch.setattr(sensors.time, "sleep", lambda s: None)
    pattern = str(tmp_path / "ttyUSB*")
    sensors.open_serial(pattern)  # nothing is plugged in
    (tmp_path / "ttyUSB1").touch()
    sensors.open_serial(pattern)
    assert opened == [pattern, str(tmp_path / "ttyUSB1")]
