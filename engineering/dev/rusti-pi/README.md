# rusty-pi

A FastAPI server that runs on Rusty's Raspberry Pi 3. It has three jobs:
- Provide telemetry to the development machine in real time.
- Tell the [voice program](../voice/README.md) what Rusty senses. That program runs next to it, and calls Groq to understand, answer and speak.
- Draw the display.

## Tech stack

Python 3.12 (slim image), FastAPI, SQLite. Speech to text, the language model and Rusty's voice come from Groq, because the Pi 3B is too slow for them. See the [voice design](../../../design/phase-2-talk.md).

## Status

| Feature | State |
| --- | --- |
| Health telemetry | Done: `GET /health` |
| Receive the sensor readings from the ESP32 | Done |
| Store the readings in SQLite | Done |
| Serve the stored readings | Done: `GET /readings` |
| Sum up the surroundings for the chat agent | Done: `GET /surroundings` |
| Notice being picked up, and a fast temperature drop | Done: `GET /event`. The voice program says a sentence about it |
| Voice conversation | In the [voice program](../voice/README.md), a container of its own. Being moved to the Pi |
| Show Rusty's eyes, with an expression for what happens | Done, on the [2.4-inch display](../../../design/wiring/display.md) |
| Decide who drives, with a PIN, and stop without a fresh command | Done: [Driving](#driving) |
| Control page for driving | Done: `/drive`, for the phone and the Mac |
| Know the battery mode: show it, and don't move on a low battery | Done with a simulated battery: [Battery](#battery). Not tried with the real one |
| Profiles, with conversations logged per profile | Planned |

**Voice requirement:** a conversation must start with a voice activation command. Otherwise Rusty burns through tokens by listening to ambient sound.

## API

`GET /health` returns:

```json
{"status": "ok", "service": "rusty-pi", "version": "20261224-001707", "uptime_seconds": 5.1, "esp32": "connected", "display": "connected", "battery": "operational", "storage": "ok"}
```

`version` is the build time of the running release. `esp32` is `connected`, `disconnected`, `not set up` or `simulated`. `display` is one of the first three. `battery` is the [mode](#battery). `storage` is `ok`, or `failing` if the last write to the database failed. The status stays `ok` in all these cases. There is no authentication, so anyone on the same network can call the API.

`GET /battery` returns `{"mode": "operational", "percent": 64, "volts": 11.31, "amperes": -0.82}`. The current is negative while the battery is used. All but the mode are `null` when there was no reading for a minute.

`PUT /talking` with `{"awake": true, "face": "thinking"}` tells what Rusty does in a conversation, and the eyes show it. The voice program repeats it every 3 seconds, because it is forgotten after 10. `{"awake": false}` ends it.

`GET /event` returns `{"event": "picked up"}` or `{"event": "temperature drop"}` as soon as it happens, and `{"event": null}` after 30 seconds without one. The voice program asks again and again. Each event is given once, within 10 seconds, and at most one every 10 minutes. While the eyes are closed, a temperature drop is not told, so that Rusty wakes nobody.

`GET /surroundings` returns the summary that the chat agent will get with every message:

```json
{"time": "Thu 21:40", "temperature_c": 18, "temperature_change_30min_c": -3,
 "humidity_pct": 41, "light": "dark", "last_motion_s": 12, "being_held": false}
```

- A value that is missing or older than 60 seconds is `unknown`.
- `temperature_change_30min_c` compares with the average from 30 to 35 minutes ago. It is `unknown` without readings from that time.
- `last_motion_s` is `none` if no movement was ever stored, and `unknown` while the sensor warms up.
- With a battery module there are also `battery`, the mode, and `battery_pct`.
- `being_held` is `true` while the tilt switch is tipped.

`GET /readings?sensor=temperature&since=2026-12-25T00:00:00Z` returns the stored readings, oldest first:

```json
{"sensor": "temperature", "unit": "C", "simulated": false,
 "readings": [{"time": "2026-12-25T19:13:45.120+00:00", "value": 25}], "more": false}
```

- `sensor` is needed: `temperature`, `humidity`, `light`, `tilt` or `motion`. Their units are in the [ESP32 README](../esp32/README.md#line-format).
- `since` needs a time zone. Without `since`, you get the last hour.
- `limit` is 1000 by default, and at most 10000. If `more` is `true`, ask again from the time of the last reading.
- A failed reading has `null` as its value, and an `error`.
- The newest readings can be missing for up to a minute, because they are written once a minute.
- A wrong question gets a 422 error that says what is wrong.

## Driving

Open `/drive` in a browser, such as `http://rusty:8000/drive`. Hold a button or an arrow key to drive, and let go to stop. Two buttons together make a curve. The stop button, the space bar and Escape always stop. The page also stops when it is hidden or another window is in front.

The page, `app/drive.html`, connects to the WebSocket `/drive/control`. All messages are JSON, and each gets an answer with a `state`.

1. It sends `{"pin": "..."}` until the state is `ok`. The others are `wrong pin`, `wait` (after 5 wrong ones, for a minute), and `no pin` (Rusty has none, so nobody can drive).
2. It sends the speeds of the wheels in percent, such as `{"left": 50, "right": -50}`: 10 times a second while a button is held, and zeros once a second otherwise. The answer also has `wheels`, which is what the ESP32 says that it does.

| `state` | Meaning |
| --- | --- |
| `ok` | Rusty follows |
| `busy` | Someone else drives, or did in the last 3 seconds |
| `stopped` | Someone pressed stop, or the page has just opened. Send zeros first, so let go of the buttons |
| `no esp32`, `not ready` | The ESP32 is not connected, or has not said yet that it can drive. That takes up to 10 seconds, and never happens with firmware before 0.4.0 |
| `low battery`, `charging` | Rusty must not move now. Afterwards, let go of the buttons first |
| `not understood` | A broken message. Rusty stops |

**By voice:** `POST /drive/move` with `{"name": "turn_left", "pin": "..."}` makes one short movement that ends by itself. The others are `turn_right`, `move_forward` and `move_back`. The answer has a `state` as above, and `seconds`, which is how long it takes. How far they go is in `MOVES` in `app/drive.py`: about 20 cm or a quarter turn, calculated and not yet measured.

`POST /drive/stop` stops Rusty at once, for everyone and without the PIN. Rusty also stops 300 ms after the last command of a page, and when the page is closed. If this program fails, the [ESP32](../esp32/README.md#driving) stops the wheels itself.

The PIN keeps others on the same network from driving by accident or for fun. It travels unencrypted, so don't use one that protects something else.

## Battery

The modes are `operational`, `low battery`, `charging` and `unknown`. What each one does is in the [design](../../../design/phase-3-drive.md#battery-modes). The limits are at the top of `app/battery.py`. To see a mode without the battery:

```bash
ESP32_SIMULATED=1 BATTERY_SIMULATED="low battery" engineering/deploy/deploy.sh --local
```

A low battery takes a minute to show.

## The eyes

| Expression | When |
| --- | --- |
| `low-battery` | The battery is low. It comes before all others, also when the screen was off |
| `low-battery-talking`, **green** | The same in a conversation |
| `idle`, `glance` | Rusty waits for "Hey Rusty". It blinks, and looks around now and then |
| `listening`, **green** | A conversation is on, so what Rusty hears goes to Groq |
| `thinking`, `talking`, `interrupted`, **green** | In a conversation |
| `in-love`, `dazzled` | Rusty answers someone who thanks or praises it. The words are in `mood` in the voice program |
| `happy`, `sad` | Goodbye, and an error such as no internet |
| `flying` | Picked up, every time, for 5 seconds |
| `cold` | The temperature dropped fast, for 8 seconds |
| `sleeping` | Dark, and nothing has moved for 5 minutes |
| Screen off | The eyes have been closed for 20 minutes. It comes back as soon as they would open |

**Only expressions of a conversation are green**, so that everyone can see when sound leaves Rusty. The others that occur in a conversation are shown only while Rusty speaks, and it sends nothing then.

They look like the eyes on the [3D models](../../../design/mechanical/bodies/README.md): flat shapes, without brows or shading. The detailed ones from before are in git, see [task 17](../../../missions/phase-2-talk/tasks/17-minimalistic-eyes.md#diary).

To change them, edit `eyes/draw.py` and run `.venv/bin/python eyes/build.py`. The Pi only shows the pictures, 15 a second at most, because sending one to the display takes 80 ms.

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
| `ESP32_PORT` | The ESP32's serial port, or a pattern such as `/dev/ttyUSB*`. Without it, there are no readings. `compose.yaml` sets it to the USB ports of the Pi |
| `ESP32_SIMULATED` | `1` invents readings. Off by default. It can't be combined with `ESP32_PORT` |
| `DISPLAY_DEVICE` | The display, or a pattern such as `/dev/fb*`. Without it, nothing is drawn. Monitors are never used |
| `DISPLAY_LIGHT` | The pins of the Pi, `/dev/gpiochip0`. Without it, or without the [wire](../../../design/wiring/display.md), the screen turns black but keeps glowing |
| `BATTERY_BUS` | The I2C bus of the battery module, `/dev/i2c-1`. Without it, or without the module, the mode is `unknown` |
| `BATTERY_SIMULATED` | A mode to pretend. Never use it on Rusty |
| `DATABASE` | The SQLite file, `rusty.db` in the current folder by default. In Docker it is on the volume `data`, which stays when a new release is deployed. Invented readings go to a separate file, `simulated-rusty.db` |
| `DARK_ABOVE` | The light value above which it is `dark`. 2500 by default. `compose.yaml` sets 3250, which was [measured](../../../missions/phase-1-sense/tasks/11-calibrate.md) |
| `TEMPERATURE_CORRECTION` | Degrees added to what the DHT11 says. 0 by default |
| `DRIVE_PIN` | The PIN for driving, 6 digits or more. Without it, nobody can drive. On Rusty, [set-drive-pin.sh](../../deploy/deploy.md#the-pin-for-driving) sets it |
| `TZ` | The time zone of `time` in `/surroundings`. `compose.yaml` sets America/Toronto |
| `LOG_LEVEL` | `INFO` logs only what is new, to spare the SD card. `DEBUG` logs every reading |

## Files

- `app/main.py`: the server
- `app/sensors.py`: reads the ESP32's [lines](../esp32/README.md#line-format), and keeps the latest reading of each sensor
- `app/drive.py`: decides whether the wheels turn, and who may turn them
- `app/battery.py`: reads the battery module, and decides on the mode
- `app/surroundings.py`: gives the readings a meaning, and sums them up
- `app/face.py`: which picture of the eyes comes next, and when they blink
- `app/light.py`: switches the light of the display, with GPIO 18
- `app/display.py`: decides what the eyes should show, finds the display and shows the pictures
- `eyes/draw.py`: draws the eyes. `eyes/build.py` saves all pictures in `app/eyes`, about 1 MB, which git does not keep. The deploy script runs it when a drawing has changed
- `app/events.py`: notices events, and keeps the last one for the voice program. At most one every 10 minutes
- `app/store.py`: writes the readings to SQLite once a minute
- `app/simulator.py`: the simulated ESP32
- `tests`, `requirements-dev.txt`: the automatic tests, and what they need
- `requirements.txt`: Python dependencies. They need prebuilt wheels for 64-bit ARM, because the image build does not compile anything.
- `Dockerfile`, `compose.yaml`: how it is built and run
