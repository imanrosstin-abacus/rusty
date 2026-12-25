# ESP32 firmware

The program for Rusty's ESP32. It reads the sensors and sends the readings over USB to [rusty-pi](../rusti-pi/README.md), which works out what they mean. See the [phase 1 design](../../../design/phase-1-sense.md).

**Status:** firmware 0.3.0 reads the four sensors of phase 1, and reports a change of light within half a second.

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
| `reading` | See below | `{"type":"reading","sensor":"temperature","value":21,"unit":"C"}` |

| Sensor | Unit | Value | Sent |
| --- | --- | --- | --- |
| `temperature` | `C` | Whole degrees, from the DHT11 | Every 10 seconds |
| `humidity` | `%` | Whole percent, from the DHT11 | Every 10 seconds |
| `light` | `raw` | 0 to 4095, the voltage on the KY-018's signal pin. **Dark is high, bright is low** | Within half a second when it changes by 400 or more, and every 10 seconds |
| `tilt` | `bool` | 1 at rest, 0 when tipped | At once when it changes, and every 10 seconds |
| `motion` | `bool` | 1 while the SR501 sees movement | At once when it changes, and every 10 seconds |

- **Movement is `null` for the first minute**, with `"error":"warming up"`, because the SR501 sends false signals then.
- The DHT11 gets three tries, 2 seconds apart, before it is reported as failed.
- **A loose wire is noticed only for the DHT11.** The others then send a value that means nothing.
- **A failed reading** has `null` as its value, and says why: `{"type":"reading","sensor":"temperature","value":null,"unit":"C","error":"no answer"}`.
- **Skip lines that are not JSON.** After a reset the ESP32's boot loader prints a few lines of plain text before the start line.
- `uptime_ms` starts again at 0 after about 50 days.

## Files

- `src/main.cpp`: the firmware. It is C++, the language of the Arduino framework. Raise `FIRMWARE` with every change, because the deploy script checks it
- `greet_on_motion.py`: an extra for the Mac, not part of the firmware. It says a greeting when the SR501 sees movement. How to run it is at the top of the file
- `platformio.ini`: board, and the fixed platform and library versions
- `requirements.txt`: the fixed PlatformIO version
