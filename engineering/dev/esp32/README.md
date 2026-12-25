# ESP32 firmware

The program for Rusty's ESP32. It reads the sensors and sends the readings over USB to [rusty-pi](../rusti-pi/README.md), which works out what they mean. See the [phase 1 design](../../../design/phase-1-sense.md).

**Status:** it builds, and sends a start line and a heartbeat. Tested on one of our boards on 2026-12-24. It does not read any sensors yet.

## Deploy

From the project root, with the ESP32 connected over USB. This also does the setup below, if needed.

```bash
engineering/deploy/deploy-esp32.sh
```

See [deploy.md](../../deploy/deploy.md#deploying-to-the-esp32).

## Set up by hand

Needs Python 3. Run once, from this folder. The first build also downloads the compiler to `~/.platformio`, which can take 10 minutes.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Use

Run these from this folder, with the ESP32 connected over USB for the last two.

| What | Command |
| --- | --- |
| Build | `.venv/bin/pio run` |
| Build and flash | `.venv/bin/pio run -t upload` |
| Watch the output (Ctrl+C to stop) | `.venv/bin/pio device monitor` |

If the ESP32 does not appear in `.venv/bin/pio device list`, try another USB cable first: some only charge.

## Line format

One JSON object per line, at 115200 baud. Every line has a `type`.

| Type | Sent | Example |
| --- | --- | --- |
| `start` | Once, after power-on or reset | `{"type":"start","firmware":"0.1.0"}` |
| `heartbeat` | Every 10 seconds | `{"type":"heartbeat","uptime_ms":10000}` |
| `reading` | From task 05 on | `{"type":"reading","sensor":"temperature","value":21,"unit":"C"}` |

- **A failed reading** has `null` as its value, and says why: `{"type":"reading","sensor":"temperature","value":null,"unit":"C","error":"no answer"}`.
- **Skip lines that are not JSON.** After a reset the ESP32's boot loader prints a few lines of plain text before the start line.
- `uptime_ms` starts again at 0 after about 50 days.

## Files

- `src/main.cpp`: the firmware. It is C++, the language of the Arduino framework. Raise `FIRMWARE` with every change, because the deploy script checks it
- `platformio.ini`: board, and the fixed platform version
- `requirements.txt`: the fixed PlatformIO version
