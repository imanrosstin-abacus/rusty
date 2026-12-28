# 08 Run Rusty on battery

**Mission:** [Phase 3: Drive](../mission.md)

## Description

The battery module feeds the Pi through its pin header, and the servos through their own regulator and fuse.

## Steps

1. The user puts the cells in, and measures plus and minus and the 5 V **before** anything is connected.
2. Take the wall supply off, then connect the Pi. Never both at once.
3. Connect the regulator with the 2 A fuse, and check its 5 V.
4. The agent watches the voltage.

## Done when

- [ ] Rusty runs on battery without undervoltage

## Test

1. [Load test](../../../engineering/qa/pi-load-tests/README.md) with everything plugged in: the power flags stay at `0x0`.
2. Both servos spin, start and stop for 5 minutes: still `0x0`.
3. Charge once in full, with someone in the room: nothing gets hot.

## Diary

Nothing yet.
