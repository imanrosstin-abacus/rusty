# Soldered board for the body

**Status: the user said yes to it on 2026-12-29. The boards, the sockets and the thin wire arrived on 2026-12-31, the plugs are on their way. Not built.** It replaces the breadboard inside Rusty. The breadboard stays in use on the desk until this board has passed its tests.

![The board from above, with the ESP32 in the middle and a plug for each sensor along the edges, and from the side](board/layout.svg)

## Why like this

- **Solder holds, friction doesn't.** On the breadboard a spring holds each wire, and driving shakes it.
- **The ESP32 and the sensors only plug in.** The iron never touches the ESP32.
- **The plugs (JST XH type) fit only one way round.** Plugs with 5 V have five or six pins, those with 3.3 V only three or four, so 5 V can't end up on a 3.3 V sensor.
- The two 5-pin plugs share the places of ground and 5 V. If they are swapped, those sensors give no readings, but nothing breaks.
- **Motor power stays off this board.** The rest of the motor wiring is in the [drive wiring](drive.md).
- **As little solder as possible:** 28 joints on the board, 12 in the sensor cables and 2 in the motor cable now, the others only when their parts are here. The plugs stand three holes away from the ESP32's sockets, and no bare wires are used.
- **Why not a ready-made board with screw terminals?** It needs no soldering, but those we found are at least 63 mm wide, and the body has room for 50.

## Round one: what to solder now

Light, tilt, temperature, movement and the two motor signals.

![The solder side seen from below: 28 joints and 15 numbered wires](board/solder-side.svg)

**The names of the holes are printed on our board:** the letters A to X along the long side, 01 to 18 along the short side. We write A1 for A and 01.

- **Top, for the plugs and the ESP32:** hold the board with A away from you. 01 is on the left.
- **Bottom, for the solder:** the side with the text "PY-5cmx7cm". With A away from you, 01 is on the **right**, as in this picture. The USB end is at X.
- **Check it once:** push a wire through A1. It must come out at A1 on the other side too. If it doesn't, stop and tell the agent.
- The print is faint. Go over A, X, 1 and 18 with a marker on both sides.
- The long pads at both short ends stay empty.

| # | From | To | Colour | What |
| --- | --- | --- | --- | --- |
| 1 | A15 | C2 | black | ground |
| 2 | C2 | L2 | black | ground |
| 3 | L2 | R2 | black | ground |
| 4 | R2 | X5 | black | ground |
| 5 | X5 | X15 | black | ground |
| 6 | A5 | B2 | red | 3.3 V |
| 7 | B2 | X4 | red | 3.3 V |
| 8 | X4 | X14 | red | 3.3 V |
| 9 | S5 | S2 | orange | 5 V for movement |
| 10 | E5 | D2 | yellow | light |
| 11 | F5 | T2 | yellow | movement |
| 12 | I5 | O2 | yellow | left motor |
| 13 | J5 | P2 | yellow | right motor |
| 14 | L5 | X6 | yellow | tilt |
| 15 | M15 | X16 | yellow | temperature |

### Step 1: practise

On the second board, with parts you can spare:

1. Push the short 3-pin socket or the 3-pin strip through the holes and solder its three legs. Both came with the ESP32 sockets, and Rusty doesn't need them.
2. **Heat the leg and the ring around the hole together for about 2 seconds, then add solder to them, not to the iron.** Take the solder away first, then the iron. A good joint is shiny and shaped like a small volcano. A ball on top of the leg hasn't stuck.
3. Now a wire. Strip 3 mm, melt a little solder on the bare end, hold it against a finished joint and melt both together. Hold still until it is hard.
4. Pull gently, and test with the multimeter: a beep from wire to leg, and none between two legs.
5. Repeat until three in a row look good. Then start on the real board.

### Step 2: the sockets for the ESP32

1. Push the **spare** ESP32 into the bare board: its rows must be 11 holes apart, counting both. If they aren't, stop and tell the agent.
2. Take it out, and push the two 20-hole sockets on its pins, so that the free hole of each is at the USB end. Put the legs into lines 5 and 15, A to T. The ESP32 is now only a tool that keeps them straight.
3. Solder **only T5 and T15.** They belong to the free holes, so no ESP32 pin gets hot. Check that the sockets are flat on the board. If one is crooked, melt its joint and press.
4. Pull the ESP32 out, straight up. It stays out until step 6.
5. Solder A5, E5, F5, I5, J5, L5, S5, A15 and M15. The other legs stay without solder.

### Step 3: the plug sockets

They wait for the plug kit. One at a time, with all openings the same way round. Tape holds them while the board is upside down.

| Plug | Legs in | Solder |
| --- | --- | --- |
| Light, 3 pins | B2 to D2 | All |
| Motors, 6 pins | K2 to P2 | K2, L2, O2, P2 |
| Movement, 5 pins | R2 to V2 | R2, S2, T2, V2 |
| Tilt, 3 pins | X4 to X6 | All |
| Temperature, 3 pins | X14 to X16 | All |

### Step 4: the wires

Fifteen insulated wires, thin and stranded (26 AWG), in the order of the table. Together they are less than 1 m. The colours are those in the picture. Use spare wires of the plug kit for black and red, with the contact cut off, and the green wire for the rest, with a piece of tape with its number on each. After each one, tick it off and test it: a beep from end to end. Cut them only a little longer than the way, and keep them flat, because there are 3 mm of room below.

### Step 5: check without the ESP32

**The ESP32 is not in the sockets, and nothing has power.** Set the multimeter to beep.

| Between | Must |
| --- | --- |
| Ground (C2) and 3.3 V (B2) | Be silent |
| Ground (C2) and 5 V (S2) | Be silent |
| 3.3 V (B2) and 5 V (S2) | Be silent |
| Each soldered leg and the soldered legs next to it | Be silent |
| C2, L2, R2, X5, X15 and A15 | Beep |
| B2, X4, X14 and A5 | Beep |

If one is wrong, look for a drop of solder between two joints. Send the agent a photo of the solder side before you go on.

### Step 6: power on

1. Put the **spare** ESP32 in: USB end at the free holes, `3V3` in A5, one free hole left at the USB end of each row. **One hole off can destroy it.**
2. No sensors yet. Plug USB into the Mac. Unplug at once if something gets hot or smells.
3. Measure against ground at each plug: 3.3 V at B2, X4 and X14, about 5 V at S2.
4. Unplug USB, connect one sensor, plug in again, and compare its reading with the breadboard's. Then the next one.
5. When all work, Rusty's own ESP32 can move over.

## The cables to the sensors

**Do these last, one sensor at a time, after the board has passed step 6 up to the voltages.** Until then the breadboard needs the sensors.

Each wire has two parts: a 13 cm wire of the plug kit, whose contact clicks into the plug housing, and a piece of a [female to female jumper wire](../../logistics/ordered.md), whose socket pushes onto the sensor's pin. One joint connects them. That is 12 joints for the four sensors, and none of them is on a sensor, so a sensor can be swapped without the iron.

**How long?** Lay a string along the way in the body first.

| Length needed | Jumper piece | Gives |
| --- | --- | --- |
| Up to 20 cm | Half a jumper wire | About 22 cm |
| Up to 30 cm | A whole one with one socket cut off | About 32 cm |

Estimates from the body model with some slack, for the [seats of the sensors](../mechanical/servo-gears/README.md#seats-for-the-small-sensors). Nobody has traced the real way, so the string decides.

| Sensor | Its place | Length | Jumper piece |
| --- | --- | --- | --- |
| Tilt | Level on a small seat at the back of the deck, above the caster | 15 to 18 cm | Half |
| Light | Under the left roof slots, plug down | 12 to 15 cm | Half |
| Temperature | In the shell, front corner on the ESP32's side. Lead its wires inwards and up: the wheel turns about 3 cm behind the plug. Pull its plug when the shell comes off | 22 to 26 cm | Whole |
| Movement | In the nose. **Measure this one last:** the front isn't final, and the way around the speaker and the display may be longer | 22 to 26 cm | Whole |

That takes 9 of the 40 jumper wires: 3 cut in half and 6 whole ones.

1. Click the kit's wires into the housing and **pull on each one.** A small tongue on the contact holds it. It must face the slot in the housing.
2. Slide a piece of heat-shrink tubing on each wire, away from the end.
3. Melt a little solder on both bare ends, hold them side by side, and melt them together. Keep still until the joint is cold, and pull on it.
4. Push the tubing over the joint and shrink it. No bare metal may show: the joints of one cable lie next to each other.
5. When the sensor works, hold its sockets with heat-shrink tubing or a cable tie, because friction alone may not survive the driving.

- **The Motors cable needs two joints:** the servo's plug has holes, not pins. Cut two male to female jumper wires and solder the halves with the pin to `left` and `right`, with heat-shrink tubing over the joints. The bare end of GND goes into the ground joint of the servo power.
- **To avoid these joints,** you would need ready-made wires with both ends. They are under "Optional, or only if needed" on the [wishlist](../../logistics/wishlist.md#optional-or-only-if-needed), and are about 16 cm long, so probably too short for most sensors.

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

Pin 1 is the one nearest to A, or for tilt and temperature the one with the lowest number.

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
