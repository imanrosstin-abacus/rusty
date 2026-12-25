# rusty-pi

A FastAPI server that runs on Rusty's Raspberry Pi 3. It has two jobs:
- Provide telemetry to the development machine in real time.
- Act as a light harness that calls a few external APIs for voice communication.

## Tech stack

Python 3.12 (slim image), FastAPI, SQLite, Piper (text to speech). Speech to text and the language model use external APIs, because the Pi 3B is too slow for Whisper. See the [voice design](../../../design/phase-2-talk.md).

## Status

| Feature | State |
| --- | --- |
| Health telemetry | Done: `GET /health` |
| Receive the sensor readings from the ESP32 | Done, kept in memory |
| Store the readings in SQLite | Planned |
| Serve the sensor readings from SQLite | Planned |
| Voice conversation | Planned |
| Control page for driving, with a PIN | Planned |
| Profiles, with conversations logged per profile | Planned |

**Voice requirement:** a conversation must start with a voice activation command. Otherwise Rusty burns through tokens by listening to ambient sound.

## API

`GET /health` returns:

```json
{"status": "ok", "service": "rusty-pi", "version": "20261224-001707", "uptime_seconds": 5.1, "esp32": "connected"}
```

`version` is the build time of the running release. `esp32` is `connected`, `disconnected`, `not set up` or `simulated`. The status stays `ok` without an ESP32. There is no authentication, so anyone on the same network can call the API.

## Run it

On this machine, from the project root:

```bash
engineering/deploy/deploy.sh --local
```

With invented readings, for developing without the ESP32:

```bash
ESP32_SIMULATED=1 engineering/deploy/deploy.sh --local
```

With the real ESP32, run it outside Docker, because Docker on a Mac can't reach the USB port. Run the [tests](../../qa/qa.md) once first, because that also installs what it needs. Then, from this folder:

```bash
ESP32_PORT=/dev/cu.usbserial-0001 .venv/bin/python -m uvicorn app.main:app
```

Only one program can read the ESP32 at a time.

To run it on Rusty, see [deploy.md](../../deploy/deploy.md).

## Settings

Environment variables:

| Name | Meaning |
| --- | --- |
| `ESP32_PORT` | The ESP32's serial port. Without it, there are no readings |
| `ESP32_SIMULATED` | `1` invents readings. Off by default. It can't be combined with `ESP32_PORT` |
| `LOG_LEVEL` | `INFO` logs only what is new, to spare the SD card. `DEBUG` logs every reading |

## Files

- `app/main.py`: the server
- `app/sensors.py`: reads the ESP32's [lines](../esp32/README.md#line-format), and keeps the latest reading of each sensor
- `app/simulator.py`: the simulated ESP32
- `tests`, `requirements-dev.txt`: the automatic tests, and what they need
- `requirements.txt`: Python dependencies. They need prebuilt wheels for 64-bit ARM, because the image build does not compile anything.
- `Dockerfile`, `compose.yaml`: how it is built and run
