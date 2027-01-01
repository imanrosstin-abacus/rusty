# Notes on the soldered board

Not needed while building. The steps are in the [guide](board.md).

The user said yes to this board on 2026-12-29. It replaces the breadboard inside Rusty. The breadboard stays in use on the desk until the board has passed its tests.

![The board from above, with the ESP32 in the middle and a plug for each sensor along the edges, and from the side](board/layout.svg)

## Why like this

- **Solder holds, friction doesn't.** On the breadboard a spring holds each wire, and driving shakes it.
- **The ESP32 and the sensors only plug in.** The iron never touches the ESP32.
- **The plugs (JST XH type) fit only one way round.** Plugs with 5 V have five or six pins, those with 3.3 V only three or four, so 5 V can't end up on a 3.3 V sensor.
- The two 5-pin plugs share the places of ground and 5 V. If they are swapped, those sensors give no readings, but nothing breaks.
- **Motor power stays off this board.** The rest of the motor wiring is in the [drive wiring](drive.md).
- **As little solder as possible:** 28 joints on the board, 12 in the sensor cables and 2 in the motor cable now, the others only when their parts are here. The plugs stand three holes away from the ESP32's sockets, and no bare wires are used.
- **Why not a ready-made board with screw terminals?** It needs no soldering, but those we found are at least 63 mm wide, and the body has room for 50.
- **Push a wire through A1 once:** it should come out at A1 on the other side. That was read from photos only.

## Later

**Don't solder these yet.** They wait for the sensors of phase 4 and for the motor stop switch. The right drop sensor has pin 32 as SDA and 33 as SCL. The firmware doesn't use them yet.

**If Rusty gets sensors that count the wheels' turns:** a 4-pin plug fits in R17 to U17 (3V3, GND, left, right), with the signals on pins 16 and 17, which are free. That assumes two sensors that run on 3.3 V with one signal each. That place was planned for the touch sensor, which the user left out on 2026-12-30. Nothing to solder there now.

The resistors (1 kΩ) lie on top, under the ESP32: F7 to F11, G11 to G7, H7 to H11 for the motor switch, and M7 to M11, N11 to N7, O7 to O11 for the echo.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 16 | X15 | L17 | black | ground |
| 17 | L17 | H17 | black | ground |
| 18 | H17 | C17 | black | ground |
| 19 | C17 | G2 | black | ground |
| 20 | G2 | H11 | black | ground |
| 21 | H11 | O11 | black | ground |
| 22 | X14 | G17 | red | 3.3 V |
| 23 | G17 | B17 | red | 3.3 V |
| 24 | B17 | F2 | red | 3.3 V |
| 25 | S2 | M17 | orange | 5 V for distance |
| 26 | H5 | H2 | blue | SCL, right drop sensor |
| 27 | G5 | I2 | green | SDA, right drop sensor |
| 28 | C15 | D17 | blue | SCL, left drop and motion |
| 29 | D17 | I17 | blue | SCL, left drop and motion |
| 30 | F15 | E17 | green | SDA, left drop and motion |
| 31 | E17 | J17 | green | SDA, left drop and motion |
| 32 | H15 | O17 | yellow | distance trigger |
| 33 | M2 | F7 | orange | motor switch, 5 V |
| 34 | F11 | G11 | bare | motor switch, joins resistors |
| 35 | G7 | H7 | bare | motor switch, joins resistors |
| 36 | F11 | B15 | yellow | motor switch, 3.3 V |
| 37 | P17 | M7 | orange | echo, 5 V |
| 38 | M11 | N11 | bare | echo, joins resistors |
| 39 | N7 | O7 | bare | echo, joins resistors |
| 40 | M11 | I15 | yellow | echo, 3.3 V |

## Size

| What | Value |
| --- | --- |
| Board | 50 x 70 mm, by its print and our caliper photos (within 0.5 mm). 18 x 24 holes, 2.54 mm apart, counted. 1.6 mm thick, not measured |
| Room in the body | 50 x 80 mm. The USB plug uses the last 10 mm. 20 mm high at the outer side, 22.5 mm is fine in the middle |
| Corner holes | About 2 mm, 46.4 x 66 mm apart, by [Adafruit's drawing](https://media.digikey.com/pdf/Data%20Sheets/Adafruit%20PDFs/4786_Web.pdf) of this common size. Our photo agrees within about 0.3 mm |
| How it is held | A [printed holder](../mechanical/servo-gears/test/board-holder): two lips in front, two springy arms behind, no screws in the board. 3 mm of air below. The holder itself sits on the tray with two M3 x 10 screws and nuts. Not tried yet |
| Height above the tray | About 20.4 mm, and 22.5 mm at the USB plug. Estimates |
| ESP32 | Rows of pins 25.4 mm apart, by [Espressif's drawing](https://dl.espressif.com/dl/schematics/esp32_devkitc_v4_dimensions.pdf). Our photo gives about 25 mm |

Bend the wires of the outer plugs inwards, and lead the USB cable towards the Pi.

The [script](board/layout.py) holds the layout. It checks that no hole is used twice, that nothing is shorted or left open, that the plugs fit next to each other, and that the pins match the firmware.
