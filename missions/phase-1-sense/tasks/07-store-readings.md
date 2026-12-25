# 07 Store the readings

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Keep the readings in SQLite, so that trends and questions about last night work. Today the container has no permanent storage: a new release would delete the database.

## Steps

1. Store the readings in SQLite, written in one batch a minute and once more at a clean shutdown.
2. Add a Docker volume for the database in `compose.yaml`. The container runs as `nobody`, so make sure that user can write to it.
3. Add `GET /readings?sensor=&since=`, with a limit on the number of results. Refuse unknown sensors with a clear error.
4. Add tests, and describe the endpoint in the [rusty-pi README](../../../engineering/dev/rusti-pi/README.md).

## Done when

- [x] Readings survive a restart and a new release
- [x] The database is written about once a minute, not for every reading

## Test

1. Run the tests: all pass.
2. Run `deploy.sh --local` with the simulated ESP32 for 3 minutes, then deploy again: `/readings` still returns the readings from before.
3. Ask for an unknown sensor: a 4xx error that names the problem.

## Diary

**2026-12-25**
- Python's own `sqlite3` is enough, so the unused `aiosqlite` is gone.
- If the database can't be written, the readings wait in memory, up to about a day of them, and `/health` says `"storage": "failing"`. The server keeps running.
- Invented readings go to a separate file, so that they never mix with real ones.
- Test 1: pass, 58 tests.
- Tests 2 and 3 in a Linux container: pass. The readings survived a new release, and an unknown sensor gets a 422 error that lists the sensors. Next: the same on the Mac.
- On the Mac: all three tests pass. With the simulated ESP32, the readings survived a second `deploy.sh --local`. With the real one, 38 readings were stored in 76 seconds, 6 of them at shutdown. The Mac repeated 34,395 broken lines after opening the port, and none was stored.
