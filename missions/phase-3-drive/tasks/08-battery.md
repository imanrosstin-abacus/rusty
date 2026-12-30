# 08 Run Rusty on battery

**Mission:** [Phase 3: Drive](../mission.md)

## Description

The battery module feeds the Pi through its pin header, and the servos through their own regulator and fuse.

## Steps

1. The user puts the cells in, and measures plus and minus and the 5 V **before** anything is connected.
2. Take the wall supply off, then connect the Pi. Never both at once.
3. Take the cells out again. Solder the regulator, the switch and the fuse holder by the [wiring guide](../../../design/wiring/drive.md#soldering-instead-of-lever-connectors), with the tips below. Put in the 2 A fuse and the cells, and check the regulator's 5 V before the servos are soldered on.
4. The agent watches the voltage.

## Soldering the thick wires

Iman's iron has no wide tip (2026-12-30). That is fine: only the two joints at the fuse holder have thick wire.

1. **Practise first** on the pieces you cut off when you shorten the fuse holder's leads.
2. Turn the iron up to about 400 °C if it is adjustable, and let it heat up fully.
3. Slide the heat-shrink tubing on, far from the joint.
4. Put a little solder on the tip, so that the heat flows across. **Use the side of the tip,** not the point.
5. Coat each bare end with solder on its own, the thick one first. **The wire itself must melt the solder,** which can take 10 seconds or more. A ball that only sits on top needs more heat.
6. Hold the two ends side by side and melt them together. Keep still until the joint is cold, pull on it, then shrink the tubing over all bare metal.

An iron of 40 W or more should do (not tried). If the thick wire won't take the solder, two small lever connectors can replace just these two joints.

## Done when

- [ ] Rusty runs on battery without undervoltage

## Test

1. [Load test](../../../engineering/qa/pi-load-tests/README.md) with everything plugged in: the power flags stay at `0x0`.
2. Both servos spin, start and stop for 5 minutes: still `0x0`.
3. Charge once in full, with someone in the room: nothing gets hot.

## Diary

Nothing yet.
