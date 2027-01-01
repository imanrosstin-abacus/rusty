# The cables to the sensors

For the [soldered board](board.md).

**Do these last, one sensor at a time, after the board has passed "Power on".** Until then the breadboard needs the sensors.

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

## Try each sensor

1. Unplug USB, connect one sensor, plug in again, and compare its reading with the breadboard's. Then the next one.
2. When all work, Rusty's own ESP32 can move over from the breadboard.
