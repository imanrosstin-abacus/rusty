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
| Sample the sensors and store the readings in SQLite | Planned |
| Serve the sensor readings from SQLite | Planned |
| Voice conversation | Planned |
| Control page for driving, with a PIN | Planned |
| Profiles, with conversations logged per profile | Planned |

**Voice requirement:** a conversation must start with a voice activation command. Otherwise Rusty burns through tokens by listening to ambient sound.

## API

`GET /health` returns:

```json
{"status": "ok", "service": "rusty-pi", "version": "20261224-001707", "uptime_seconds": 5.1}
```

`version` is the build time of the running release. There is no authentication, so anyone on the same network can call the API.

## Run it

On this machine, from the project root:

```bash
engineering/deploy/deploy.sh --local
```

To run it on Rusty, see [deploy.md](../../deploy/deploy.md).

## Files

- `app/main.py`: the server
- `requirements.txt`: Python dependencies. They need prebuilt wheels for 64-bit ARM, because the image build does not compile anything.
- `Dockerfile`, `compose.yaml`: how it is built and run
