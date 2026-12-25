# Wiring for phase 1: Sense

How to connect the four sensors to one ESP32. The pins come from the [phase 1 design](../phase-1-sense.md#wiring-one-esp32-also-used-in-phases-3-and-4).

## Schematic

![Schematic: four sensors, each with ground and one signal wire to the ESP32. The SR501 runs on 5 V, the others on 3.3 V](phase-1-schematic.svg)

## Layout

![Layout: the sensors on the left, the breadboard in the middle, the ESP32 on the right, and 19 numbered wires](phase-1-layout.svg)

- **The ESP32 and the sensors lie next to the breadboard.** The socket end of a wire goes on their pins, the pin end goes into the breadboard. The ESP32 does not go into the breadboard: it is so wide that it would cover the holes we need.
- **Left rails only:** red `+` is 3.3 V, blue `-` is ground. Any hole of the same rail will do.
- **Trust the labels printed on your parts**, not the order of the pins in the drawing. The one exception is the KY-018: **on ours, `S` and `-` are swapped.** Wired by its labels it always reads 0, as we measured on 2026-12-25.
- **5 V goes to the SR501 and nowhere else.** It has its own row, 22, marked pink. Only wires 15 and 16 go there, because 5 V can damage the ESP32's other pins. Never put it on the red rail.

## Before you start

You need one ESP32, one breadboard, the KY-018, tilt switch, DHT11 and SR501, and **19 jumper wires with a pin at one end and a socket at the other**.

1. **Unplug the ESP32 from USB.**
2. Do not use the DHT11's own 3-wire cable. It has sockets at both ends, and its colors are misleading: in our photo the red wire is on `-`.
3. Set up the SR501, see below.

## The SR501

![The SR501 without its dome: VCC, OUT and GND are printed next to the pins](../../logistics/raw/photos/sr501.jpg)

- **The labels are under the white dome.** Seen from this side, with the pins at the top, they are `VCC`, `OUT`, `GND` from left to right.
- **From the back, where the pins stick out, the order is mirrored:** with the pins at the top, `GND`, `OUT`, `VCC`. `OUT` is always in the middle. Swapping `VCC` and `GND` can destroy the sensor, so mark `VCC` on the back before you put the dome on again.
- Put the dome back on. It is the lens, and without it the sensor hardly sees anything.
- Turn the delay knob all the way counterclockwise, for the shortest signal, and leave the distance knob in the middle. Set the yellow jumper to `H`, so that the signal stays on while something keeps moving. If the knobs have no labels, leave them: we find out which is which in task 05.

## Finding the ESP32 pins

Hold the board with the labels facing you and the USB port at the bottom, as in the [photo](../../logistics/raw/photos/esp32.jpg). Count from the top. The pins stick out at the back, so check the label at the edge again before you push a socket on.

| Pin | Side | Position from the top |
| --- | --- | --- |
| `3V3` | Left | 1 |
| `34` | Left | 5 |
| `35` | Left | 6 |
| `14` | Left | 12 |
| `GND` | Left | 14 |
| `5V` | Left | 19, the last one |
| `4` | Right | 13 |

## The wires

"Socket on" is the end that goes on a part, "pin in" the end that goes into the breadboard.

| # | Socket on | Pin in | What it does |
| --- | --- | --- | --- |
| 1 | ESP32 `3V3` | `+` rail | 3.3 V for the rail |
| 2 | ESP32 `GND` | `-` rail | Ground for the rail |
| 3 | KY-018 middle pin | `+` rail | Power |
| 4 | KY-018 pin labeled `S` | `-` rail | Ground. The labels of our KY-018 are swapped, see below |
| 5 | KY-018 pin labeled `-` | Row 5, `a` | Signal, analog |
| 6 | ESP32 `34` | Row 5, `e` | Signal, analog |
| 7 | Tilt switch `VCC` | `+` rail | Power |
| 8 | Tilt switch `GND` | `-` rail | Ground |
| 9 | Tilt switch `DO` | Row 15, `a` | Signal |
| 10 | ESP32 `14` | Row 15, `e` | Signal |
| 11 | DHT11 `+` | `+` rail | Power |
| 12 | DHT11 `-` | `-` rail | Ground |
| 13 | DHT11 `out` | Row 25, `a` | Signal |
| 14 | ESP32 `4` | Row 25, `e` | Signal |
| 15 | ESP32 `5V` | Row 22, `e` | **5 V**, only for the SR501 |
| 16 | SR501 `VCC` | Row 22, `a` | **5 V** power |
| 17 | SR501 `GND` | `-` rail | Ground |
| 18 | SR501 `OUT` | Row 20, `a` | Signal |
| 19 | ESP32 `35` | Row 20, `e` | Signal |

The KY-018, tilt switch and DHT11 run on 3.3 V. A sensor can't send out more than its own supply, so they are safe for the ESP32.

The SR501 is the exception. It needs at least 4.5 V, but has its own regulator and sends out only 3.3 V, according to its [data sheet](https://docs.particle.io/assets/datasheets/makerkit/pir-sensor.pdf). We have not measured ours.

## Check, then power on

1. **Check for shorts by eye.** Follow each wire from end to end and tick it off in the table. No wire from a `VCC`, `+` or `3V3` pin may end in the `-` rail, and none from a `GND` or `-` pin in the `+` rail. Row 22 holds only wires 15 and 16, and neither touches a rail or row 20. No bare metal may touch other metal.
2. **With a multimeter, if you have one:** still unplugged, measure between the `+` and `-` rails, then between row 22 and each rail. A beep in continuity mode means a short: do not power on.
   To check the SR501's signal as well, leave wire 19 off at first. Power on, wave at the sensor and measure between row 20 and the `-` rail. It must stay at or below 3.3 V. Unplug, then add wire 19.
3. Plug the ESP32 into the Mac. A light on the tilt switch should come on. The KY-018 has no light. **Unplug at once** if something gets hot or smells, or if the light on the ESP32 stays off.
4. Send the agent a photo of the result.
