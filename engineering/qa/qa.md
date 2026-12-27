# QA

How we check that rusty-pi works.

## Automatic tests

From the project root. They need no ESP32 and no Docker:

```bash
engineering/qa/test.sh
```

The first run installs what they need in `engineering/dev/rusti-pi/.venv`. Extra arguments go to pytest, such as `-k simulator`. They must pass before a deployment.

## Sanity tests

**Automatic:** every [deployment](../deploy/deploy.md) waits for the container to become healthy, then checks that `/health` returns the version it just deployed. A release that never becomes healthy is rolled back.

**On demand**, against Rusty:

```bash
curl -fsS http://rusty:8000/health
```

Against this machine, which also builds and starts the current code:

```bash
engineering/deploy/deploy.sh --local
```

Expect `"status":"ok"` and the version you deployed.

## Load tests on the Pi

Checks voltage, speed and temperature while the Pi works hard. It takes about 13 minutes:

```bash
engineering/qa/pi-load-tests/load-test.sh
```

The method and all results are in [load tests on the Pi](pi-load-tests/README.md). Last result, 2026-12-26: a narrow fail because of heat.

## Deploy pipeline test results

Tested on 2026-12-24. "Stand-in" means the Pi's commands ran on the development machine, with an image built for that machine.

| Case | Where | Result |
| --- | --- | --- |
| First deployment, then a second one | Stand-in | Pass |
| Broken release rolls back to the previous one | Stand-in | Pass |
| Broken first release is removed | Stand-in | Pass |
| 32-bit OS is refused | Stand-in | Pass |
| `--local` | Development machine | Pass |
| File system errors stop the deployment | Rusty | Pass |
| Successful deployment, on the new SD card | Rusty | Pass |
| Unreachable host stops the deployment | Development machine | Pass |
| Unknown option is refused | Development machine | Pass |
| `deploy-esp32.sh`: build, flash and version check | ESP32 on the development machine | Pass |
| `--local`, without an ESP32 | Development machine | Pass, 2026-12-25 |
| `deploy-esp32.sh`: missing port and unknown option are refused | Development machine | Pass |
