# Soldered board for the body

**Status: proposed on 2026-12-30, not approved, not built.** It replaces the breadboard inside Rusty. The breadboard stays in use on the desk until this board has passed its tests.

![The board from above, with the ESP32 in the middle and a plug for each sensor along the edges, and from the side](board/layout.svg)

## Why like this

- **Solder holds, friction doesn't.** On the breadboard a spring holds each wire, and driving shakes it.
- **The ESP32 and the sensors still plug in,** so each can be swapped without a soldering iron.
- **The plugs (JST XH type) fit only one way round.** Plugs with 5 V have five or six pins, those with 3.3 V only three or four, so 5 V can't end up on a 3.3 V sensor.
- The two 5-pin plugs share the places of ground and 5 V. If they are swapped, those sensors give no readings, but nothing breaks.
- **Motor power stays off this board.** Only the motors' signals, a ground and the switch's 5 V wire come here. The rest is in the [drive wiring](drive.md).

## Size

| What | Value |
| --- | --- |
| Board | 50 x 70 mm, 1.6 mm thick, 18 x 24 holes, 2.54 mm apart |
| Room in the body | 50 x 80 mm. The USB plug uses the last 10 mm. 20 mm high at the outer side, 22.5 mm is fine in the middle |
| Corner holes | 2.0 mm, 46.4 x 66 mm apart, from [Adafruit's drawing](https://media.digikey.com/pdf/Data%20Sheets/Adafruit%20PDFs/4786_Web.pdf) of this common size. Measure ours |
| How it is held | Printed corner pockets and clips, no screws. 3 mm of air below |
| Height above the tray | About 20.4 mm, and 22.5 mm at the USB plug. Estimates |
| ESP32 | Rows of pins 25.4 mm apart, 11 holes counting both, by [Espressif's drawing](https://dl.espressif.com/dl/schematics/esp32_devkitc_v4_dimensions.pdf). Our photo gives about 25 mm. Check before soldering |

Bend the wires of the outer sensor plugs inwards, and lead the USB cable towards the Pi.

## Plugs

| Plug | Pin 1 to last | To the part |
| --- | --- | --- |
| Light | 3V3, GND, signal | **Our KY-018 has swapped labels: GND goes to `S`, the signal to `-`** |
| Tilt | 3V3, GND, signal | `VCC`, `GND`, `DO` |
| Temperature | 3V3, GND, signal | `+`, `-`, `out` |
| Movement | GND, 5 V, signal, empty, empty | `GND`, `VCC`, `OUT` |
| Motors | GND, GND, 5 V in, empty, left, right | Wires 9, 10, 7 and 8 of the [drive wiring](drive.md#wires). The second GND is spare |
| Drop sensors, motion sensor | 3V3, GND, SCL, SDA | Phase 4 |
| Distance | GND, 5 V, empty, trigger, echo | Phase 4 |
| Touch | 3V3, GND, signal | Only if the touch sensor comes back |

The right drop sensor has pin 32 as SDA and 33 as SCL. The firmware doesn't use them yet.

## Before soldering

1. Push the ESP32 into the bare board: the rows must be 11 holes apart. If they are 10 apart, stop and tell the agent.
2. **Put the sockets on the ESP32 first,** then into the board, and solder two pins of each. That keeps them straight. Then take the ESP32 out and solder the rest.

## Wires on the underside

Columns are A to R from the left, rows 1 to 24 from the top, **seen from above. From below, left and right are swapped.**

First four bare wires as rails, soldered along the holes: ground C2 to C22 and P1 to P22, 3.3 V D1 to D20 and R2 to R20. All other wires are insulated, except the short ones marked "bare".

The resistors (1 kΩ) lie on top, under the ESP32: G6 to K6, K7 to G7, G8 to K8, and G13 to K13, K14 to G14, G15 to K15.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 1 | E1 | D1 | red | 3.3 V to the left rail |
| 2 | E14 | C14 | black | ground to the left rail |
| 3 | O1 | P1 | black | ground to the right rail |
| 4 | C22 | P22 | black | joins the two ground rails |
| 5 | D20 | R20 | red | joins the two 3.3 V rails |
| 6 | B2 | D2 | red | Light: 3.3 V |
| 7 | B3 | C3 | black | Light: ground |
| 8 | B6 | D6 | red | Drop sensor, right: 3.3 V |
| 9 | B7 | C7 | black | Drop sensor, right: ground |
| 10 | B11 | C11 | black | Motors: ground |
| 11 | B12 | C12 | black | Motors: ground |
| 12 | B18 | C18 | black | Movement (SR501): ground |
| 13 | Q2 | R2 | red | Drop sensor, left: 3.3 V |
| 14 | Q3 | P3 | black | Drop sensor, left: ground |
| 15 | Q7 | R7 | red | Motion sensor: 3.3 V |
| 16 | Q8 | P8 | black | Motion sensor: ground |
| 17 | Q12 | P12 | black | Distance (HC-SR04): ground |
| 18 | Q18 | R18 | red | Temperature (DHT11): 3.3 V |
| 19 | Q19 | P19 | black | Temperature (DHT11): ground |
| 20 | D24 | D20 | red | Tilt: 3.3 V |
| 21 | E24 | C22 | black | Tilt: ground |
| 22 | N24 | R20 | red | Touch: 3.3 V |
| 23 | O24 | P22 | black | Touch: ground |
| 24 | E5 | B4 | yellow | Light: signal |
| 25 | E8 | B8 | blue | Drop sensor, right: SCL |
| 26 | E7 | B9 | green | Drop sensor, right: SDA |
| 27 | E9 | B15 | yellow | Left motor: signal |
| 28 | E10 | B16 | yellow | Right motor: signal |
| 29 | E6 | B20 | yellow | Movement: signal |
| 30 | E19 | B19 | orange | Movement: 5 V |
| 31 | E19 | Q13 | orange | Distance: 5 V |
| 32 | O3 | Q4 | blue | Drop sensor, left: SCL |
| 33 | O6 | Q5 | green | Drop sensor, left: SDA |
| 34 | Q4 | Q9 | blue | Motion sensor: SCL |
| 35 | Q5 | Q10 | green | Motion sensor: SDA |
| 36 | O8 | Q15 | yellow | Distance: trigger |
| 37 | O13 | Q20 | yellow | Temperature: signal |
| 38 | E12 | F24 | yellow | Tilt: signal |
| 39 | E11 | P24 | yellow | Touch: signal |
| 40 | B13 | G6 | orange | Motor switch: 5 V to the first resistor |
| 41 | K6 | K7 | bare | Motor switch: joins resistors 1 and 2 |
| 42 | G7 | G8 | bare | Motor switch: joins resistors 2 and 3 |
| 43 | K6 | O2 | yellow | Motor switch: 3.3 V to pin 23 |
| 44 | K8 | P8 | black | Motor switch: ground |
| 45 | Q16 | G13 | orange | Echo: 5 V to the first resistor |
| 46 | K13 | K14 | bare | Echo: joins resistors 1 and 2 |
| 47 | G14 | G15 | bare | Echo: joins resistors 2 and 3 |
| 48 | K13 | O9 | yellow | Echo: 3.3 V to pin 18 |
| 49 | K15 | P15 | black | Echo: ground |

The [script](board/layout.py) holds the layout. It checks that no hole is used twice, that nothing is shorted or left open, that the plugs fit next to each other, and that the pins match the firmware.

## Test before use

1. **Without the ESP32,** with a multimeter: no beep between ground and 3.3 V, ground and 5 V, or 3.3 V and 5 V. Then every wire in the table beeps from end to end.
2. ESP32 in, no sensors: the USB light comes on, 3.3 V and 5 V are at the right pins of each plug.
3. One sensor after another, and compare the readings with the breadboard.

