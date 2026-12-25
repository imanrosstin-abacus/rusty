import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(autouse=True)
def settings(monkeypatch):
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
