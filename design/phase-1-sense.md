# Phase 1: Sense

**Goal:** the chat agent knows the conditions around it, and can use them in a conversation.

> "Is it cold in here?" "It's 18 degrees, and it has dropped 3 degrees in the last half hour."

## What the agent gets to know

All sensors are in the [inventory](../logistics/inventory.md).

| Fact | Sensor | Read every |
| --- | --- | --- |
| Temperature, and its trend | DHT11 | 10 s |
| Humidity | DHT11 | 10 s |
| Bright or dark | KY-018 light sensor | 10 s, and at once when it changes a lot |
| Picked up or tipped over | Tilt switch | At once |
| Someone moved nearby | SR501, only while Rusty stands still | At once |

Phase 4 adds free space around Rusty. Phase 5 adds who is there and where.

## How it reaches the agent

There are three ways. Keeping them apart is the main design decision here:

1. **Summary with every message.** rusty-pi adds a short text, about 100 tokens:

   ```json
   {"time": "Thu 21:40", "temperature_c": 18, "temperature_change_30min_c": -3,
    "humidity_pct": 41, "light": "dark", "last_motion_s": 12, "being_held": false}
   ```

2. **A tool for details.** The agent calls `get_history(sensor, hours)` for questions such as "was it colder last night?"
3. **Events.** "Picked up" or a fast temperature drop can make Rusty speak first. These replies are fixed sentences, so they cost nothing and need no internet. At most one every 10 minutes.

## Bottlenecks

- **Meaning, not data.** Sending raw readings wastes tokens, and a small model reads trends badly. rusty-pi therefore works out trends and words such as "dark" itself.
- **Old readings.** A value older than 60 seconds is sent as `unknown`, so that the agent does not state something false.
- **Accuracy.** The DHT11 is only accurate to ±2 °C. That is enough for "is it cold in here?", but not for small changes. Our BMP280 is more accurate and also measures air pressure, but its pins need soldering, so it is left out for now.
- **Rusty's own heat.** The DHT11 sits outside at the front, away from the Pi. Compare it with a room thermometer and store the difference.
- **Movement, not presence.** The SR501 sees warm things that move, up to about 7 m away. It misses someone who sits still, and Rusty's own driving triggers it. It also needs about a minute after power-on before its signal means anything.
- **Storage** is not a problem: about 1.7 MB a day.

## Options

| | Option | For | Against |
| --- | --- | --- | --- |
| Reader | Sensors on the Pi | One computer | No analog inputs; wiring faults can damage the Pi |
| | **ESP32 over USB (chosen)** | Owned, analog inputs, exact timing | A second program to maintain |
| Context | Agent asks for every value with a tool | Fewest tokens | One more round trip, so a slower answer |
| | **Short summary every time, tool for history (chosen)** | Instant answers | About 100 extra tokens a message: too cheap to matter |

## Wiring (one ESP32, also used in phases 3 and 4)

To connect the sensors, follow the [wiring guide](wiring/phase-1-sense.md).

| Pin | Connects to |
| --- | --- |
| 21, 22 | I2C bus 1, from phase 4: motion sensor, left drop sensor |
| 32, 33 | I2C bus 2: right drop sensor |
| 25, 26 | Left and right servo |
| 19 / 18 | HC-SR04 trigger / echo |
| 4 | DHT11 |
| 34 | Light sensor (analog) |
| 27 | Free. Was planned for the [touch sensor](#the-touch-sensor-found-again) |
| 14 | Tilt switch |
| 35 | SR501 movement sensor. Its supply is the `5V` pin |
| 23 | Senses the motor stop switch, through a divider ([wiring](wiring/drive.md#sensing-the-switch)). The firmware does not read it yet |

- This uses 13 pins and avoids the ones that affect how the ESP32 starts. The second ESP32 is a spare.
- **HC-SR04 echo is 5 V, and the ESP32 accepts 3.3 V.** Use a divider of 1 kΩ and 2 kΩ.
- **The SR501 needs a 5 V supply**, but its signal is 3.3 V, so it needs no divider.
- Analog inputs work only on pins 32 to 39 while Wi-Fi is on.

## The touch sensor, found again

The TTP223B was part of the first design. It was dropped on 2026-12-24 because it was lost, and found on 2026-12-26. **Decided 2026-12-30:** the user leaves it out of the build. The original plan, kept for reference:

- **Fact:** "someone touched Rusty", sent at once, with the time of the last touch in the summary.
- **Event:** a touch can make Rusty speak first, with a fixed sentence. It shares the limit of one sentence every 10 minutes.
- **Wiring:** signal on pin 27, which is still free.

Its place on the body was never decided.

## Software

The ESP32 sends one JSON line per reading. rusty-pi stores them in SQLite and writes once a minute. Endpoints: `/surroundings` (the summary), `/readings?sensor=&since=`.

## Compromise

Up to a minute of readings is lost if the power fails. In return the SD card gets one write a minute.

## Tests

1. Unplug the ESP32: within 60 seconds the summary says `unknown`, and it recovers when plugged in.
2. Ask "is it dark?" with the lights on and off: the answer is right both times.
3. Pick Rusty up: it reacts within a second.
4. Walk past while Rusty stands still: `last_motion_s` starts again from 0.
