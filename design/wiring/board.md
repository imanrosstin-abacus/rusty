# Soldered board for the body

**Status: the user said yes to it on 2026-12-29. Parts ordered on 2026-12-30, not built.** It replaces the breadboard inside Rusty. The breadboard stays in use on the desk until this board has passed its tests.

![The board from above, with the ESP32 in the middle and a plug for each sensor along the edges, and from the side](board/layout.svg)

## Why like this

- **Solder holds, friction doesn't.** On the breadboard a spring holds each wire, and driving shakes it.
- **The ESP32 and the sensors only plug in.** The iron never touches the ESP32.
- **The plugs (JST XH type) fit only one way round.** Plugs with 5 V have five or six pins, those with 3.3 V only three or four, so 5 V can't end up on a 3.3 V sensor.
- The two 5-pin plugs share the places of ground and 5 V. If they are swapped, those sensors give no readings, but nothing breaks.
- **Motor power stays off this board.** The rest of the motor wiring is in the [drive wiring](drive.md).
- **As little solder as possible:** 28 joints on the board, 12 at the sensors and 2 in the motor cable now, the others only when their parts are here. The plugs stand three holes away from the ESP32's sockets, and no bare wires are used.
- **Why not a ready-made board with screw terminals?** It needs no soldering, but those we found are at least 63 mm wide, and the body has room for 50.

## Round one: what to solder now

Light, tilt, temperature, movement and the two motor signals.

![The solder side seen from below: 28 joints and 15 numbered wires](board/solder-side.svg)

Letters A to R are the columns and 1 to 24 the rows, from above with the USB side at the bottom. **From below, left and right are swapped, as in this picture.** Write the letters and a few row numbers on both sides of the board with a marker.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 1 | O1 | B3 | black | ground |
| 2 | B3 | B12 | black | ground |
| 3 | B12 | B18 | black | ground |
| 4 | B18 | E24 | black | ground |
| 5 | E24 | O24 | black | ground |
| 6 | E1 | B2 | red | 3.3 V |
| 7 | B2 | D24 | red | 3.3 V |
| 8 | D24 | N24 | red | 3.3 V |
| 9 | E19 | B19 | orange | 5 V for movement |
| 10 | E5 | B4 | yellow | light |
| 11 | E6 | B20 | yellow | movement |
| 12 | E9 | B15 | yellow | left motor |
| 13 | E10 | B16 | yellow | right motor |
| 14 | E12 | F24 | yellow | tilt |
| 15 | O13 | P24 | yellow | temperature |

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
5. Solder E1, E5, E6, E9, E10, E12, E19, O1 and O13. The other legs stay without solder.

### Step 3: the plug sockets

One at a time, with all openings the same way round. Tape holds them while the board is upside down.

| Plug | Legs in | Solder |
| --- | --- | --- |
| Light, 3 pins | B2 to B4 | All |
| Motors, 6 pins | B11 to B16 | B11, B12, B15, B16 |
| Movement, 5 pins | B18 to B22 | B18, B19, B20, B22 |
| Tilt, 3 pins | D24 to F24 | All |
| Temperature, 3 pins | N24 to P24 | All |

### Step 4: the wires

Fifteen insulated wires, thin and stranded (26 AWG), in the order of the table. Together they are less than 1 m. The colours are those in the picture. Use spare wires of the plug kit for black and red, with the contact cut off, and the green wire for the rest, with a piece of tape with its number on each. After each one, tick it off and test it: a beep from end to end. Cut them only a little longer than the way, and keep them flat, because there are 3 mm of room below.

### Step 5: check without the ESP32

**The ESP32 is not in the sockets, and nothing has power.** Set the multimeter to beep.

| Between | Must |
| --- | --- |
| Ground (B3) and 3.3 V (B2) | Be silent |
| Ground (B3) and 5 V (B19) | Be silent |
| 3.3 V (B2) and 5 V (B19) | Be silent |
| Each soldered leg and the soldered legs next to it | Be silent |
| B3, B12, B18, E24, O24 and O1 | Beep |
| B2, D24, N24 and E1 | Beep |

If one is wrong, look for a drop of solder between two joints. Send the agent a photo of the solder side before you go on.

### Step 6: power on

1. Put the **spare** ESP32 in: USB end at the free holes, `3V3` in E1, one free hole left at the USB end of each row. **One hole off can destroy it.**
2. No sensors yet. Plug USB into the Mac. Unplug at once if something gets hot or smells.
3. Measure against ground at each plug: 3.3 V at B2, D24 and N24, about 5 V at B19.
4. Unplug USB, connect one sensor, plug in again, and compare its reading with the breadboard's. Then the next one.
5. When all work, Rusty's own ESP32 can move over.

## The cables to the sensors

**Do these last, one sensor at a time, after the board has passed step 6 up to the voltages.** Until then the breadboard needs the sensors.

The kit's wires have an XH contact at one end, which clicks into the empty plug housings. The other end is bare: solder it straight to the pin of the sensor. That is 12 joints for the four sensors. The cable still unplugs at the board, and nothing can shake loose at the sensor.

1. Click the wires into the housing and **pull on each one.** A small tongue on the contact holds it. It must face the slot in the housing.
2. Slide a piece of heat-shrink tubing on each wire, away from the end.
3. Melt a little solder on the wire's bare end and on the sensor's pin, hold them together, and heat both for about 2 seconds. Let the sensor cool between joints.
4. Push the tubing over the joint and shrink it.

- The wires are 13 cm long. For a longer way, solder a piece of the thin wire in between.
- **The Motors cable needs two joints:** the servo's plug has holes, not pins. Cut two male to female jumper wires and solder the halves with the pin to `left` and `right`, with heat-shrink tubing over the joints. The bare end of GND goes into the ground joint of the servo power.
- **To replace a sensor without the iron,** you would need wires with a DuPont socket at the far end. They are under "Buy only if needed" on the [wishlist](../../logistics/wishlist.md#buy-only-if-needed).

**Go by the position in the plug, not by the wire's colour.** Beep each wire from the board to the sensor's end before you connect a sensor.

| Plug | Pin 1 to last | To the part |
| --- | --- | --- |
| Light | 3V3, GND, signal | **Our KY-018 has swapped labels: GND goes to `S`, the signal to `-`** |
| Tilt | 3V3, GND, signal | `VCC`, `GND`, `DO` |
| Temperature | 3V3, GND, signal | `+`, `-`, `out` |
| Movement | GND, 5 V, signal, empty, empty | `GND`, `VCC`, `OUT` |
| Motors | empty, GND, 5 V in, empty, left, right | Wires 9, 10, 7 and 8 of the [drive wiring](drive.md#wires). Wire 10 comes later |
| Drop sensors, motion sensor | 3V3, GND, SCL, SDA | Phase 4 |
| Distance | GND, 5 V, empty, trigger, echo | Phase 4 |

Pin 1 is the one with the lowest row number, or the one furthest left for tilt and temperature, seen from above.

## Later

**Don't solder these yet.** They wait for the sensors of phase 4 and for the motor stop switch. The right drop sensor has pin 32 as SDA and 33 as SCL. The firmware doesn't use them yet.

**If Rusty gets sensors that count the wheels' turns:** a 4-pin plug fits in Q18 to Q21 (3V3, GND, left, right), with the signals on pins 16 and 17, which are free. That assumes two sensors that run on 3.3 V with one signal each. That place was planned for the touch sensor, which the user left out on 2026-12-30. Nothing to solder there now.

The resistors (1 kΩ) lie on top, under the ESP32: G6 to K6, K7 to G7, G8 to K8 for the motor switch, and G13 to K13, K14 to G14, G15 to K15 for the echo.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 16 | O24 | Q12 | black | ground |
| 17 | Q12 | Q8 | black | ground |
| 18 | Q8 | Q3 | black | ground |
| 19 | Q3 | B7 | black | ground |
| 20 | B7 | K8 | black | ground |
| 21 | K8 | K15 | black | ground |
| 22 | N24 | Q7 | red | 3.3 V |
| 23 | Q7 | Q2 | red | 3.3 V |
| 24 | Q2 | B6 | red | 3.3 V |
| 25 | B19 | Q13 | orange | 5 V for distance |
| 26 | E8 | B8 | blue | SCL, right drop sensor |
| 27 | E7 | B9 | green | SDA, right drop sensor |
| 28 | O3 | Q4 | blue | SCL, left drop and motion |
| 29 | Q4 | Q9 | blue | SCL, left drop and motion |
| 30 | O6 | Q5 | green | SDA, left drop and motion |
| 31 | Q5 | Q10 | green | SDA, left drop and motion |
| 32 | O8 | Q15 | yellow | distance trigger |
| 33 | B13 | G6 | orange | motor switch, 5 V |
| 34 | K6 | K7 | bare | motor switch, joins resistors |
| 35 | G7 | G8 | bare | motor switch, joins resistors |
| 36 | K6 | O2 | yellow | motor switch, 3.3 V |
| 37 | Q16 | G13 | orange | echo, 5 V |
| 38 | K13 | K14 | bare | echo, joins resistors |
| 39 | G14 | G15 | bare | echo, joins resistors |
| 40 | K13 | O9 | yellow | echo, 3.3 V |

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
