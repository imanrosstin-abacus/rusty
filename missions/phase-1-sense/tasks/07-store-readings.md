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

- [ ] Readings survive a restart and a new release
- [ ] The database is written about once a minute, not for every reading

## Test

1. Run the tests: all pass.
2. Run `deploy.sh --local` with the simulated ESP32 for 3 minutes, then deploy again: `/readings` still returns the readings from before.
3. Ask for an unknown sensor: a 4xx error that names the problem.

## Diary

Nothing yet.
