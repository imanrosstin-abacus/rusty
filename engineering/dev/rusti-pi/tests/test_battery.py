import fcntl
import os
import time

import pytest
from fastapi.testclient import TestClient

from app import battery
from app.battery import CHARGING, LOST_S, LOW, OPERATIONAL, READ_S, READINGS, SURE, UNKNOWN, Battery, Ina219, percent
from app.drive import Driver, Wheels
from app.main import app

FULL, HALF, EMPTY = 12.4, 10.95, 10.0
ON_BATTERY, CHARGER = -0.8, 1.5


@pytest.fixture
def pack():
    """A battery whose voltage and current the test sets."""

    class Pack:
        now, volts, amperes, broken = 100.0, HALF, ON_BATTERY, False

        def __init__(self):
            self.battery = Battery(self.read, lambda: self.now)

        def read(self):
            if self.broken:
                raise OSError("no answer")
            return self.volts, self.amperes

        def after(self, readings, volts=None, amperes=None):
            self.volts, self.amperes = volts or self.volts, amperes or self.amperes
            for _ in range(readings):
                self.now += READ_S
                self.battery.step()
            return self.battery.mode

    return Pack()


def test_the_level_follows_the_voltage():
    levels = [percent(v / 10) for v in range(80, 130)]
    assert levels == sorted(levels) and levels[0] == 0 and levels[-1] == 100
    assert percent(HALF) == 50


def test_low_only_after_a_whole_minute(pack):
    assert pack.after(SURE) == OPERATIONAL
    assert pack.after(READINGS) == OPERATIONAL
    assert pack.after(3, 9.5) == OPERATIONAL  # the motors start, and the voltage drops for a moment
    assert pack.after(READINGS, HALF) == OPERATIONAL
    assert pack.after(READINGS, EMPTY) == LOW


def test_does_not_start_with_a_low_battery_because_of_one_dip(pack):
    assert pack.after(READINGS - 1, EMPTY) == OPERATIONAL
    assert pack.after(1) == LOW


def test_only_the_charger_ends_a_low_battery(pack):
    pack.after(READINGS, EMPTY)
    assert pack.after(READINGS, HALF) == LOW  # without a load the voltage rises again
    assert pack.after(SURE - 1, amperes=CHARGER) == LOW
    assert pack.after(1) == CHARGING


def test_a_short_charge_is_not_enough(pack):
    pack.after(READINGS, EMPTY)
    pack.after(READINGS, FULL, CHARGER)  # charging raises the voltage
    assert pack.after(SURE, 10.4, ON_BATTERY) == LOW
    pack.after(READINGS, FULL, CHARGER)
    assert pack.after(SURE, HALF, ON_BATTERY) == OPERATIONAL


def test_a_full_battery_still_counts_as_plugged_in(pack):
    assert pack.after(SURE, FULL, 0.001) == CHARGING


def test_a_loose_wire_changes_nothing(pack):
    pack.after(READINGS, EMPTY)
    pack.broken = True
    assert pack.after(3) == LOW and pack.battery.connected
    pack.now += LOST_S
    assert pack.battery.mode == LOW and pack.battery.summary() == {"mode": LOW, "percent": None, "volts": None, "amperes": None}


def test_without_a_battery_everything_is_as_usual(pack):
    pack.broken = True
    assert pack.after(READINGS) == UNKNOWN
    assert pack.battery.hindrance() is None and not pack.battery.low()


# The wheels

def test_the_wheels_stop_and_stay():
    now, reason, sent = [100.0], [None], []
    wheels = Wheels(lambda left, right: sent.append((left, right)) or True, lambda: now[0], lambda: reason[0])
    page, voice = Driver(), Driver()
    wheels.drive(page, 0, 0)
    assert wheels.drive(page, 50, 50) == "ok"
    wheels.step()
    reason[0] = LOW
    wheels.step()
    assert sent == [(50, 50), (0, 0)]
    assert wheels.drive(page, 50, 50) == LOW and wheels.drive(page, 0, 0) == LOW and wheels.move(voice, "turn_left") == LOW
    reason[0] = None
    assert wheels.drive(page, 50, 50) == "stopped"  # the button is still held
    assert wheels.drive(page, 0, 0) == "ok" and wheels.drive(page, 50, 50) == "ok"


def test_a_spoken_movement_is_cut_short():
    now, reason, sent = [100.0], [None], []
    wheels = Wheels(lambda left, right: sent.append((left, right)) or True, lambda: now[0], lambda: reason[0])
    wheels.move(Driver(), "move_forward")
    wheels.step()
    reason[0] = CHARGING
    wheels.step()
    assert sent[-1] == (0, 0)


# The chip

class Chip:
    """An INA219 on a pretend bus."""

    def __init__(self, monkeypatch, address=0x41, volts=11.4, amperes=-0.8):
        self.address, self.register, self.used = address, 0, None
        self.registers = {0: 0x399F, 1: round(amperes * 1000) & 0xFFFF, 2: round(volts / 0.004) << 3 | 2}
        monkeypatch.setattr(os, "open", lambda *_: 99)
        monkeypatch.setattr(os, "close", lambda _: None)
        monkeypatch.setattr(os, "write", self.write)
        monkeypatch.setattr(os, "read", lambda _, n: self.answers() or self.registers[self.register].to_bytes(2, "big"))
        monkeypatch.setattr(fcntl, "ioctl", lambda _, request, address: setattr(self, "used", address))
        monkeypatch.setattr(battery.time, "sleep", lambda _: None)

    def answers(self):
        if self.used != self.address:
            raise OSError("nobody answers")

    def write(self, _, data):
        self.answers()
        self.register = data[0]
        if len(data) == 3:
            self.registers[data[0]] = int.from_bytes(data[1:], "big")


@pytest.mark.parametrize("address, amperes", [(0x41, -0.8), (0x40, 1.5)])
def test_reads_the_chip(monkeypatch, address, amperes):
    chip = Chip(monkeypatch, address, amperes=amperes)
    assert Ina219("/dev/i2c-1").read() == pytest.approx((11.4, amperes))
    assert chip.registers[0] == Ina219.SETTINGS


def test_another_chip_is_not_a_battery(monkeypatch):
    chip = Chip(monkeypatch)
    chip.write = None
    monkeypatch.setattr(os, "write", lambda _, data: chip.answers())  # it keeps none of the settings
    with pytest.raises(OSError, match="no battery module"):
        Ina219("/dev/i2c-1").read()


# The server

@pytest.fixture
def settings(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "rusty.db"))
    monkeypatch.setenv("ESP32_SIMULATED", "1")
    monkeypatch.setenv("DRIVE_PIN", "123456")
    monkeypatch.setattr(battery, "READ_S", 0.005)
    return monkeypatch


def test_the_server_without_a_battery(settings, tmp_path):
    settings.setenv("BATTERY_BUS", str(tmp_path / "missing"))
    with TestClient(app) as client:
        assert client.get("/health").json()["battery"] == UNKNOWN
        assert client.get("/battery").json()["percent"] is None
        assert "battery" not in client.get("/surroundings").json()


@pytest.mark.parametrize("mode, state", [(OPERATIONAL, "ok"), (LOW, LOW), (CHARGING, CHARGING)])
def test_the_three_modes(settings, mode, state):
    settings.setenv("BATTERY_SIMULATED", mode)
    with TestClient(app) as client:
        end = time.monotonic() + 5
        while client.get("/health").json()["battery"] != mode or app.state.reader.wheels is None:
            assert time.monotonic() < end
            time.sleep(0.01)
        assert client.get("/surroundings").json()["battery"] == mode
        assert client.post("/drive/move", json={"name": "turn_left", "pin": "123456"}).json()["state"] == state
        assert app.state.feelings.now() == ("low-battery" if mode == LOW else "idle")


def test_a_wrong_simulation_is_refused(settings):
    settings.setenv("BATTERY_SIMULATED", "yes")
    with pytest.raises(ValueError, match="BATTERY_SIMULATED"), TestClient(app):
        pass
