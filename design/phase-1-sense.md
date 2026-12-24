# Phase 1: Sense

**Goal:** the chat agent knows the conditions around it, and can use them in a conversation.

> "Is it cold in here?" "It's 18 degrees, and it has dropped 3 degrees in the last half hour."

## What the agent gets to know

All sensors are in the [inventory](../logistics/inventory.md).

| Fact | Sensor | Read every |
| --- | --- | --- |
| Temperature, and its trend | BMP280 | 10 s |
| Humidity | DHT11 | 10 s |
| Air pressure, and its trend | BMP280 | 10 s |
| Bright or dark | LM393 light sensor | 10 s |
| Someone moved nearby | SR501, only when parked | At once |
| Someone touched Rusty | TTP223B | At once |
| Picked up or tipped over | Tilt switch | At once |

Phase 4 adds free space around Rusty. Phase 5 adds who is there and where.

## How it reaches the agent

There are three ways. Keeping them apart is the main design decision here:

1. **Summary with every message.** rusty-pi adds a short text, about 100 tokens:

   ```json
   {"time": "Thu 21:40", "temperature_c": 18.2, "temperature_change_30min_c": -3.1,
    "humidity_pct": 41, "light": "dark", "last_motion_s": 12, "being_held": false}
   ```

2. **A tool for details.** The agent calls `get_history(sensor, hours)` for questions such as "was it colder last night?"
3. **Events.** "Picked up", "touched" or a fast temperature drop can make Rusty speak first. These replies are fixed sentences, so they cost nothing and need no internet. At most one every 10 minutes.

## Bottlenecks

- **Meaning, not data.** Sending raw readings wastes tokens, and a small model reads trends badly. rusty-pi therefore works out trends and words such as "dark" itself.
- **Old readings.** A value older than 60 seconds is sent as `unknown`, so that the agent does not state something false.
- **Accuracy.** The DHT11 is only accurate to ±2 °C. Temperature comes from the BMP280, and the DHT11 gives only humidity.
- **Rusty's own heat.** The BMP280 sits outside at the front, away from the Pi. Compare it with a room thermometer and store the difference.
- **Storage** is not a problem: about 1.7 MB a day.

## Options

| | Option | For | Against |
| --- | --- | --- | --- |
| Reader | Sensors on the Pi | One computer | No analog inputs; wiring faults can damage the Pi |
| | **ESP32 over USB (chosen)** | Owned, analog inputs, exact timing | A second program to maintain |
| Context | Agent asks for every value with a tool | Fewest tokens | One more round trip, so a slower answer |
| | **Short summary every time, tool for history (chosen)** | Instant answers | About 100 extra tokens a message: too cheap to matter |

## Wiring (one ESP32, also used in phases 3 and 4)

| Pin | Connects to |
| --- | --- |
| 21, 22 | I2C bus 1: BMP280, motion sensor, left drop sensor |
| 32, 33 | I2C bus 2: right drop sensor |
| 25, 26 | Left and right servo |
| 19 / 18 | HC-SR04 trigger / echo |
| 4 | DHT11 |
| 34 | Light sensor (analog) |
| 27 | Touch |
| 14 | Tilt switch |
| 35 | SR501 motion |
| 23 | Senses the motor stop switch |

- This uses 14 pins and avoids the ones that affect how the ESP32 starts. The second ESP32 is a spare.
- **HC-SR04 echo is 5 V, and the ESP32 accepts 3.3 V.** Use a divider of 1 kΩ and 2 kΩ.
- Analog inputs work only on pins 32 to 39 while Wi-Fi is on.

## Software

The ESP32 sends one JSON line per reading. rusty-pi stores them in SQLite and writes once a minute. Endpoints: `/surroundings` (the summary), `/readings?sensor=&since=`.

## Compromise

Up to a minute of readings is lost if the power fails. In return the SD card gets one write a minute.

## Tests

1. Unplug the ESP32: within 60 seconds the summary says `unknown`, and it recovers when plugged in.
2. Ask "is it dark?" with the lights on and off: the answer is right both times.
3. Pick Rusty up: it reacts within a second.
