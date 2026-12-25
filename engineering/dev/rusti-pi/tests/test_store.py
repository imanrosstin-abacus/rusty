import time

from app import store as store_module
from app.sensors import Reading
from app.store import Store


def reading(value, sensor="temperature"):
    return Reading(sensor, value, "C", None, 1000.0 + value)


def stored(store) -> list:
    return [value for _, value, _ in store.read("temperature", 0, 100_000)]


def test_survives_a_restart(tmp_path):
    for value in (1, 2):
        store = Store(tmp_path / "x.db")
        store.start()
        store.add(reading(value))
        store.stop()  # writes what is left
    assert stored(store) == [1, 2]
    assert all(isinstance(v, int) for v in stored(store))


def test_writes_in_batches(tmp_path, monkeypatch):
    monkeypatch.setattr(store_module, "WRITE_EVERY_S", 0.3)
    store = Store(tmp_path / "x.db")
    store.start()
    for value in range(50):
        store.add(reading(value))
    assert stored(store) == []  # still waiting
    time.sleep(0.6)
    assert stored(store) == list(range(50))
    store.stop()


def test_readings_wait_until_the_database_works(tmp_path):
    folder = tmp_path / "later"
    store = Store(folder / "x.db")
    for value in (1, 2):
        store.add(reading(value))
        store.write()
    assert not store.working
    folder.mkdir()
    store.add(reading(3))
    store.write()
    assert store.working and stored(store) == [1, 2, 3]


def test_drops_the_oldest_when_too_many_wait(tmp_path, monkeypatch):
    monkeypatch.setattr(store_module, "MAX_WAITING", 3)
    folder = tmp_path / "later"
    store = Store(folder / "x.db")
    for value in range(5):
        store.add(reading(value))
        store.write()
    folder.mkdir()
    store.write()
    assert stored(store) == [2, 3, 4]
