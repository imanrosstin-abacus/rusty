# Soldered board for the body

**Status: the user said yes to it on 2026-12-29. Parts not bought, not built.** It replaces the breadboard inside Rusty. The breadboard stays in use on the desk until this board has passed its tests.

![The board from above, with the ESP32 in the middle and a plug for each sensor along the edges, and from the side](board/layout.svg)

## Why like this

- **Solder holds, friction doesn't.** On the breadboard a spring holds each wire, and driving shakes it.
- **The ESP32 and the sensors only plug in.** The iron never touches the ESP32.
- **The plugs (JST XH type) fit only one way round.** Plugs with 5 V have five or six pins, those with 3.3 V only three or four, so 5 V can't end up on a 3.3 V sensor.
- The two 5-pin plugs share the places of ground and 5 V. If they are swapped, those sensors give no readings, but nothing breaks.
- **Motor power stays off this board.** The rest of the motor wiring is in the [drive wiring](drive.md).
- **Made for a beginner at soldering:** 22 joints now, the others only when their parts are here. The plugs stand three holes away from the ESP32's sockets, and no bare wires are used.
- **Why not a ready-made board with screw terminals?** It needs no soldering, but those we found are at least 63 mm wide, and the body has room for 50.

## Round one: what to solder now

Light, tilt, temperature and movement.

**The motors wait.** The user may choose [faster motors](../mechanical/faster-drive.md), which need more pins and send up to 12.6 V where this layout expects 5 V. So the Motors plug and everything for the motor switch stay off the board until that is decided. If the new motors win, the place for the right drop sensor can move to the touch sensor's, and rows 6 to 16 of column B are then free for a bigger motor plug.

![The solder side seen from below: 22 joints and 12 numbered wires](board/solder-side.svg)

Letters A to R are the columns and 1 to 24 the rows, from above with the USB side at the bottom. **From below, left and right are swapped, as in this picture.** Write the letters and a few row numbers on both sides of the board with a marker.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 1 | O1 | B3 | black | ground |
| 2 | B3 | B18 | black | ground |
| 3 | B18 | E24 | black | ground |
| 4 | E24 | O24 | black | ground |
| 5 | E1 | B2 | red | 3.3 V |
| 6 | B2 | D24 | red | 3.3 V |
| 7 | D24 | N24 | red | 3.3 V |
| 8 | E19 | B19 | orange | 5 V for movement |
| 9 | E5 | B4 | yellow | light |
| 10 | E6 | B20 | yellow | movement |
| 11 | E12 | F24 | yellow | tilt |
| 12 | O13 | P24 | yellow | temperature |

### Step 1: practise

On the second board, with parts you can spare:

1. Push a 3-pin plug socket through the holes and solder its three legs.
2. **Heat the leg and the ring around the hole together for about 2 seconds, then add solder to them, not to the iron.** Take the solder away first, then the iron. A good joint is shiny and shaped like a small volcano. A ball on top of the leg hasn't stuck.
3. Now a wire. Strip 3 mm, melt a little solder on the bare end, hold it against a finished joint and melt both together. Hold still until it is hard.
4. Pull gently, and test with the multimeter: a beep from wire to leg, and none between two legs.
5. Repeat until three in a row look good. Then start on the real board.

### Step 2: the sockets for the ESP32

1. Push the **spare** ESP32 into the bare board: its rows must be 11 holes apart, counting both. If they aren't, stop and tell the agent.
2. Take it out, and push the two 20-hole sockets on its pins, so that the free hole of each is at the USB end. Put the legs into columns E and O, rows 1 to 20. The ESP32 is now only a tool that keeps them straight.
3. Solder **only E20 and O20.** They belong to the free holes, so no ESP32 pin gets hot. Check that the sockets are flat on the board. If one is crooked, melt its joint and press.
4. Pull the ESP32 out, straight up. It stays out until step 6.
5. Solder E1, E5, E6, E12, E19, O1 and O13. The other legs stay without solder.

### Step 3: the plug sockets

One at a time, with all openings the same way round. Tape holds them while the board is upside down.

| Plug | Legs in | Solder |
| --- | --- | --- |
| Light, 3 pins | B2 to B4 | All |
| Movement, 5 pins | B18 to B22 | B18, B19, B20, B22 |
| Tilt, 3 pins | D24 to F24 | All |
| Temperature, 3 pins | N24 to P24 | All |

### Step 4: the wires

Twelve insulated wires, in the order of the table. After each one, tick it off and test it: a beep from end to end. Cut them only a little longer than the way, and keep them flat, because there are 3 mm of room below.

### Step 5: check without the ESP32

**The ESP32 is not in the sockets, and nothing has power.** Set the multimeter to beep.

| Between | Must |
| --- | --- |
| Ground (B3) and 3.3 V (B2) | Be silent |
| Ground (B3) and 5 V (B19) | Be silent |
| 3.3 V (B2) and 5 V (B19) | Be silent |
| Each soldered leg and the soldered legs next to it | Be silent |
| B3, B18, E24, O24 and O1 | Beep |
| B2, D24, N24 and E1 | Beep |

If one is wrong, look for a drop of solder between two joints. Send the agent a photo of the solder side before you go on.

### Step 6: power on

1. Put the **spare** ESP32 in: USB end at the free holes, `3V3` in E1, one free hole left at the USB end of each row. **One hole off can destroy it.**
2. No sensors yet. Plug USB into the Mac. Unplug at once if something gets hot or smells.
3. Measure against ground at each plug: 3.3 V at B2, D24 and N24, about 5 V at B19.
4. Unplug USB, connect one sensor, plug in again, and compare its reading with the breadboard's. Then the next one.
5. When all work, Rusty's own ESP32 can move over.

## The cables to the sensors

The kit has plugs with wires on one end. The sensors have pins, so each wire needs a socket at the other end: cut a [female to female jumper wire](../../logistics/ordered.md) in half, solder it to the plug's wire, and cover the joint with heat-shrink tubing. Slide the tubing on **before** soldering.

**Go by the position in the plug, not by the wire's colour.** Beep each wire from the board to the sensor's end before you connect a sensor.

| Plug | Pin 1 to last | To the part |
| --- | --- | --- |
| Light | 3V3, GND, signal | **Our KY-018 has swapped labels: GND goes to `S`, the signal to `-`** |
| Tilt | 3V3, GND, signal | `VCC`, `GND`, `DO` |
| Temperature | 3V3, GND, signal | `+`, `-`, `out` |
| Movement | GND, 5 V, signal, empty, empty | `GND`, `VCC`, `OUT` |
| Motors | empty, GND, 5 V in, empty, left, right | Not yet, see above. For the servos: wires 9, 10, 7 and 8 of the [drive wiring](drive.md#wires) |
| Drop sensors, motion sensor | 3V3, GND, SCL, SDA | Phase 4 |
| Distance | GND, 5 V, empty, trigger, echo | Phase 4 |
| Touch | 3V3, GND, signal | Only if the touch sensor comes back |

Pin 1 is the one with the lowest row number, or the one furthest left for tilt and temperature, seen from above.

## Later

**Don't solder these yet.** They wait for the sensors of phase 4 and for the choice of motors. **The motor part is only right for the servos.** The right drop sensor has pin 32 as SDA and 33 as SCL. The firmware doesn't use them yet.

The resistors (1 kΩ) lie on top, under the ESP32: G6 to K6, K7 to G7, G8 to K8 for the motor switch, and G13 to K13, K14 to G14, G15 to K15 for the echo.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 13 | O24 | Q19 | black | ground |
| 14 | Q19 | Q12 | black | ground |
| 15 | Q12 | Q8 | black | ground |
| 16 | Q8 | Q3 | black | ground |
| 17 | Q3 | B7 | black | ground |
| 18 | B7 | K8 | black | ground |
| 19 | K8 | K15 | black | ground |
| 20 | K15 | B12 | black | ground |
| 21 | N24 | Q18 | red | 3.3 V |
| 22 | Q18 | Q7 | red | 3.3 V |
| 23 | Q7 | Q2 | red | 3.3 V |
| 24 | Q2 | B6 | red | 3.3 V |
| 25 | B19 | Q13 | orange | 5 V for distance |
| 26 | E11 | Q20 | yellow | touch |
| 27 | E8 | B8 | blue | SCL, right drop sensor |
| 28 | E7 | B9 | green | SDA, right drop sensor |
| 29 | O3 | Q4 | blue | SCL, left drop and motion |
| 30 | Q4 | Q9 | blue | SCL, left drop and motion |
| 31 | O6 | Q5 | green | SDA, left drop and motion |
| 32 | Q5 | Q10 | green | SDA, left drop and motion |
| 33 | O8 | Q15 | yellow | distance trigger |
| 34 | E9 | B15 | yellow | left motor |
| 35 | E10 | B16 | yellow | right motor |
| 36 | B13 | G6 | orange | motor switch, 5 V |
| 37 | K6 | K7 | bare | motor switch, joins resistors |
| 38 | G7 | G8 | bare | motor switch, joins resistors |
| 39 | K6 | O2 | yellow | motor switch, 3.3 V |
| 40 | Q16 | G13 | orange | echo, 5 V |
| 41 | K13 | K14 | bare | echo, joins resistors |
| 42 | G14 | G15 | bare | echo, joins resistors |
| 43 | K13 | O9 | yellow | echo, 3.3 V |

## Size

| What | Value |
| --- | --- |
| Board | 50 x 70 mm, 1.6 mm thick, 18 x 24 holes, 2.54 mm apart |
| Room in the body | 50 x 80 mm. The USB plug uses the last 10 mm. 20 mm high at the outer side, 22.5 mm is fine in the middle |
| Corner holes | 2.0 mm, 46.4 x 66 mm apart, from [Adafruit's drawing](https://media.digikey.com/pdf/Data%20Sheets/Adafruit%20PDFs/4786_Web.pdf) of this common size. Measure ours |
| How it is held | Printed corner pockets and clips, no screws. 3 mm of air below |
| Height above the tray | About 20.4 mm, and 22.5 mm at the USB plug. Estimates |
| ESP32 | Rows of pins 25.4 mm apart, by [Espressif's drawing](https://dl.espressif.com/dl/schematics/esp32_devkitc_v4_dimensions.pdf). Our photo gives about 25 mm |

Bend the wires of the outer plugs inwards, and lead the USB cable towards the Pi.

The [script](board/layout.py) holds the layout. It checks that no hole is used twice, that nothing is shorted or left open, that the plugs fit next to each other, and that the pins match the firmware.
