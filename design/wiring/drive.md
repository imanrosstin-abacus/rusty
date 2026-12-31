# Wiring for phase 3: Drive

How the battery feeds the Pi and the two servos in Rusty itself. For one servo on the desk, use the [desk test](servo-desk-test.md) instead.

**Status: not built.** The battery module and the regulator are here since 2026-12-29, the battery cells are not. What we don't know about them yet is under [Measure first](#measure-first).

![Schematic: the battery module feeds both servos through a fuse, a switch and a regulator, and the Pi directly. The ESP32 sends the signals](drive-schematic.svg)

## The rules

- **The servos never get their power from the Pi or the ESP32.**
- **One supply for the Pi at a time.** Take wires 11 and 12 off the Pi before you plug in the wall supply.
- **Battery voltage, up to 12.6 V, stays in wires 1 to 4.** It destroys the Pi, the ESP32 and the servos.
- **Every ground is connected**, or the servos don't understand the signal.

## What you need

| Part | For |
| --- | --- |
| Battery cable with an XH2.54 plug at both ends, about 15 cm. [Comes with the module](https://www.waveshare.com/ups-module-3s.htm?sku=23884) | Cut it in half. One half is the start of wires 1 and 4 |
| Lever connectors, or [solder](#soldering-instead-of-lever-connectors) and heat-shrink tubing. For 24 to 12 AWG, such as [WAGO 221](https://www.homedepot.ca/product/wago-221-lever-nut-combo-kit-40-pack/1001971273): 4 with two holes, 2 with five holes | They join thick and thin wires without solder. The leads of our fuse holder are 12 AWG, much thicker than the others |
| Stranded wire, 22 AWG or thicker, red and black | Wires 2, 3, 9 and 10, and any that is too short |
| 4 wires with sockets at both ends, 22 AWG or thicker, 10 to 15 cm, 2 red and 2 black | Wires 11 and 12. Ordinary jumper wires are too thin, so [make them](#making-the-wires-for-the-pi) |
| 4 jumper wires with a pin and a socket | Wires 7 and 8, and pin 23 |
| Toggle switch, and 3 resistors of 1 kΩ | Motor stop, and the wire that senses it |

After the desk test, cut only the **red and brown** wires of each servo, about 3 cm behind the plug, and strip the ends. The orange wire stays in the plug.

## Wires

Trust the labels, not the colours, on the module and the regulator.

**With the [soldered board](board.md)** in the body, wires 7 to 10 go to its Motors plug instead of the ESP32 and the breadboard: 7 to `left`, 8 to `right`, 9 to `GND`, 10 to `5 V in`. The three resistors for the switch then sit on that board.

| # | From | To | Colour, thickness |
| --- | --- | --- | --- |
| 1 | Module, battery plus | Fuse holder with a **2 A** fuse, in a lever connector | Red, as supplied |
| 2 | Fuse holder, other end | Motor stop switch, in a lever connector | Red, 22 AWG |
| 3 | Switch, other contact | Regulator **input** plus | Red, 22 AWG |
| 4 | Module, battery minus | Regulator **input** minus, in a lever connector | Black, as supplied |
| 5 | Regulator **output** plus | **5 V joint**, five holes: both servos' red wires, and wire 10 | Red, as supplied |
| 6 | Regulator **output** minus | **Ground joint**, five holes: both servos' brown wires, and wire 9 | Black, as supplied |
| 7 | Left servo, orange, in its plug | ESP32 `25` | Jumper wire |
| 8 | Right servo, orange, in its plug | ESP32 `26` | Jumper wire |
| 9 | Ground joint | Blue `-` rail of the breadboard, which already goes to the ESP32's `GND` | Black, 22 AWG |
| 10 | 5 V joint | Row 30 of the breadboard, see [below](#sensing-the-switch) | Red, 22 AWG |
| 11 | Module, 5 V, two wires | Pi pins 2 and 4 | Red, 22 AWG |
| 12 | Module, ground, two wires | Pi pins 6 and 9 | Black, 22 AWG |
| 13 | Module, `SDA` | Pi pin 3 | Jumper wire. For the [battery level](../phase-3-drive.md#battery-modes) |
| 14 | Module, `SCL` | Pi pin 5 | Jumper wire |

- **The regulator's input wires are the shorter, thicker ones**, says its [shop page](https://www.pishop.ca/product/ubec-dcdc-step-down-buck-converter-5v-3a-output/). The output wires are longer and thinner. If ours are labelled, go by the labels.
- **The fuse sits as close to the module as it can.** It protects everything behind it. Its place and the regulator's are [under the deck, beside the caster](../mechanical/servo-gears/README.md#under-the-deck-caster-regulator-fuse-wires-and-gear-cover).
- **Wire 4 must hold well.** If it comes loose, the servos' current finds its way back through the breadboard and the Pi. Pull on it gently when the joint is done.
- **The Pi's fan** shares pin 4: its red wire joins one of the red wires of 11 soldered or in a small lever connector. Its black wire goes on pin 14.

### Soldering instead of lever connectors

Works for all six joints, and saves buying the connectors. **Only with the cells out of the module and nothing plugged in.**

1. **Four joints of two wires:** module plus to fuse holder, fuse holder to wire 2, wire 3 to regulator input plus, module minus to regulator input minus.
2. **Measure before the other two.** Do step 3 of [the check](#check-then-power-on) with the regulator alone. Then take the cells out again.
3. **Two joints of four wires:** the 5 V joint and the ground joint.

- Slide the heat-shrink tubing on **first**, far from the joint. Twist the bare ends together over about 1 cm, heat the wire, and let it draw in the solder. Pull on it when it is cold, then shrink the tubing over all bare metal.
- **The leads of the fuse holder are thick** and soak up heat, in the first two joints only. The [tips for them](../../missions/phase-3-drive/tasks/08-battery.md#soldering-the-thick-wires) are in the battery task.
- Never cover the fuse holder itself: the fuse must stay replaceable.
- To take out a servo later, you have to cut its wires. Leave them a few centimetres longer.
- **The fan's** red wire can be soldered to one red wire of 11 in the same way.

### Making the wires for the Pi

Wires 11 and 12 carry up to about 2.5 A. A whole jumper wire is so thin that the Pi would lose voltage, but its ends are fine. They come from the [female to female jumper wires](../../logistics/ordered.md).

1. Cut both ends off 4 jumper wires, with about 2 cm of wire left on each.
2. Cut 2 red and 2 black pieces of the 22 AWG wire, so that each finished wire is 10 to 15 cm long.
3. Slide heat-shrink tubing on, solder an end to each side, and shrink the tubing over the joints. That makes 8 joints.
4. Pull on each joint, and beep each wire from end to end.

Use both red wires and both black wires: each pair shares the current.

### Sensing the switch

This tells Rusty that you have stopped the motors. **It can wait:** the firmware doesn't read pin 23 yet, and the switch works without it.

The three resistors turn 5 V into about 3.3 V, all that the ESP32 accepts:

1. Wire 10 goes into row 30.
2. The first resistor goes from row 30 to row 28.
3. The second goes from row 28 to row 27, and the third from row 27 to the `-` rail.
4. A jumper wire goes from row 28 to ESP32 `23`, 2nd from the top on the right.

**Row 30 carries 5 V.** Nothing else goes there, and it never touches the red rail.

### Where the pins are

| ESP32 pin | Side | From the top |
| --- | --- | --- |
| `25` | Left | 9 |
| `26` | Left | 10 |
| `23` | Right | 2. Check the label |

## Sensors and display in the body

The connections stay as they are: [sensors](phase-1-sense.md#the-wires), [display](display.md#wires). Only the lengths change, and we measure those when the body is chosen.

- **Light sensor:** its suggested place is on the shell, and the shell lifts off. So its three wires get a plug inside, and enough slack to lift the shell and unplug it.
- **Display:** its wires stay as short as possible, since they carry fast signals. It stands on the deck, so lifting the shell doesn't pull on them.
- Keep all signal wires away from the wheels and from wires 1 to 6.

## Measure first

With a multimeter, the cells in, and **nothing else connected**. Waveshare doesn't document these.

1. **Which wire of the battery cable is plus?** It should read 9 to 12.6 V. Mark it. The two ends of the cable may be wired differently, so measure the half you will use.
2. **Does the module's own switch turn off the battery output too?** If it doesn't, the servo side stays live when Rusty is off, and the motor stop switch must be off as well.
3. **Which pins of the header are 5 V and ground?** 5 V should read 4.9 to 5.3 V.
   **`SDA` and `SCL` must never read more than 3.4 V**, or they damage the Pi. The back of the board has a small bridge marked `I2C`, with `3V3` at one end and `5V` at the other. We can't tell from the [photo](../../logistics/raw/photos/battery-module-back.jpg) how it is set. If they read about 5 V, don't connect wires 13 and 14, and tell the agent.
4. **Is battery minus the same as the header's ground?** Module off: the multimeter should beep between them. If it doesn't, stop and tell the agent.

## Check, then power on

Do it in this order. Each step adds one part.

1. **All off:** module off, motor stop switch off, fuse out. Tick off every wire in the table. Put tape on bare ends.
2. **Test for shorts:** no beep between plus and minus at the regulator's input, at its output, and between Pi pins 2 and 6.
3. **The regulator alone:** servos, wires 9 and 10 off the joints. Fuse in, module on, motor stop switch on. The output must read 4.75 to 5.25 V, plus on the red wire. Switch off again.
4. **The servos:** connect them, and wires 9 and 10. Wheels in the air. The ESP32 gets its power from the Mac or the Pi first, then switch the motors on. They should stand still, or creep slowly.
5. **If you built the sensing:** before pin 23 is connected, row 28 must read at most 3.5 V.
6. **The Pi last:** shut it down and unplug its wall supply. Measure once more that the red wires carry plus. **These pins have no fuse, so swapped wires can destroy the Pi.** Module off, connect 11 and 12, module on.
7. The agent watches the voltage while you drive.

**Stop:** the motor stop switch cuts both servos, and the Pi stays on. If something smells or gets hot, switch off the module too.

## No pin is used twice

- **ESP32:** 25, 26 and 23 are new. The sensors use 34, 14, 4 and 35, and phase 4 uses 18, 19, 21, 22, 32 and 33.
- **Pi:** 2, 3, 4, 5, 6 and 9 for the module, 14 for the fan. The display uses 12, 17 to 20 and 22 to 24.

## Still open

- **A place in the body** for the regulator, the fuse and the lever connectors. The fuse must be reachable.
- **The charger.** Waveshare lists it as optional. Check that one is in the box.
