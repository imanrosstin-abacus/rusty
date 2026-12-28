# 05 Write the wiring guide

**Mission:** [Phase 3: Drive](../mission.md)

## Description

One guide for the servos, their regulator, the fuse, the stop switch and the battery module, with a drawing, like the one for the [sensors](../../../design/wiring/phase-1-sense.md).

## Steps

1. Draw every wire, with its colour, thickness and both ends.
2. Say what to check before the power goes on: plus and minus, 5 V at the regulator, and the common ground.
3. Give the light sensor and the display their wires in the finished body.

## Done when

- [x] The guide covers every wire that tasks 06, 08 and 10 need

## Test

1. Check each pin against the design, the firmware and the wiring of the sensors: no pin is used twice.
2. The user can follow it without asking.

## Diary

### 2026-12-28

- Wrote the [guide](../../../design/wiring/drive.md) and its drawing.
- **Test 1 passed:** compared with the design, the firmware and the wiring of the sensors and the display, no pin is used twice. One clash is solved: the fan and the battery module both wanted pins 4 and 6 of the Pi, so the fan shares pin 4 and gets 14.
- **Test 2 waits:** the user hasn't read it yet.
- Waveshare documents neither the polarity of the battery cable nor what the module's switch turns off. The guide starts with measuring them.
- The firmware doesn't read pin 23. The switch works without it.
- New on the wishlist: lever connectors, and thicker wires for the Pi.
