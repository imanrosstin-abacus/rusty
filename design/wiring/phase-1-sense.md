# Wiring for phase 1: Sense

How to connect the three sensors to one ESP32. The pins come from the [phase 1 design](../phase-1-sense.md#wiring-one-esp32-also-used-in-phases-3-and-4).

## Schematic

![Schematic: three sensors, each on 3.3 V and ground, with one signal wire to the ESP32](phase-1-schematic.svg)

## Layout

![Layout: the sensors on the left, the breadboard in the middle, the ESP32 on the right, and 14 numbered wires](phase-1-layout.svg)

- **The ESP32 and the sensors lie next to the breadboard.** The socket end of a wire goes on their pins, the pin end goes into the breadboard. The ESP32 does not go into the breadboard: it is so wide that it would cover the holes we need.
- **Left rails only:** red `+` is 3.3 V, blue `-` is ground. Any hole of the same rail will do.
- **Trust the labels printed on your parts**, not the order of the pins in the drawing.
- **Do not use the `5V` pin.** Nothing here needs it, and 5 V can damage the ESP32's other pins.

## Before you start

You need one ESP32, one breadboard, the KY-018, tilt switch and DHT11, and **14 jumper wires with a pin at one end and a socket at the other**.

1. **Unplug the ESP32 from USB.**
2. Do not use the DHT11's own 3-wire cable. It has sockets at both ends, and its colors are misleading: in our photo the red wire is on `-`.

## Finding the ESP32 pins

Hold the board with the labels facing you and the USB port at the bottom, as in the [photo](../../logistics/raw/photos/esp32.jpg). Count from the top. The pins stick out at the back, so check the label at the edge again before you push a socket on.

| Pin | Side | Position from the top |
| --- | --- | --- |
| `3V3` | Left | 1 |
| `34` | Left | 5 |
| `14` | Left | 12 |
| `GND` | Left | 14 |
| `4` | Right | 13 |

## The wires

"Socket on" is the end that goes on a part, "pin in" the end that goes into the breadboard.

| # | Socket on | Pin in | What it does |
| --- | --- | --- | --- |
| 1 | ESP32 `3V3` | `+` rail | 3.3 V for the rail |
| 2 | ESP32 `GND` | `-` rail | Ground for the rail |
| 3 | KY-018 middle pin | `+` rail | Power |
| 4 | KY-018 `-` | `-` rail | Ground |
| 5 | KY-018 `S` | Row 5, `a` | Signal, analog |
| 6 | ESP32 `34` | Row 5, `e` | Signal, analog |
| 7 | Tilt switch `VCC` | `+` rail | Power |
| 8 | Tilt switch `GND` | `-` rail | Ground |
| 9 | Tilt switch `DO` | Row 15, `a` | Signal |
| 10 | ESP32 `14` | Row 15, `e` | Signal |
| 11 | DHT11 `+` | `+` rail | Power |
| 12 | DHT11 `-` | `-` rail | Ground |
| 13 | DHT11 `out` | Row 25, `a` | Signal |
| 14 | ESP32 `4` | Row 25, `e` | Signal |

All three sensors run on 3.3 V. A sensor can't send out more than its own supply, so no ESP32 pin gets more than 3.3 V.

## Check, then power on

1. **Check for shorts by eye.** Follow each wire from end to end and tick it off in the table. No wire from a `VCC`, `+` or `3V3` pin may end in the `-` rail, and none from a `GND` or `-` pin in the `+` rail. No bare metal may touch other metal.
2. **With a multimeter, if you have one:** still unplugged, measure between the `+` and `-` rails. A beep in continuity mode means a short: do not power on.
3. Plug the ESP32 into the Mac. A light on the tilt switch should come on. **Unplug at once** if something gets hot or smells, or if the light on the ESP32 stays off.
4. Send the agent a photo of the result.
