# 06 Test the servos on the desk

**Mission:** [Phase 3: Drive](../mission.md)

## Description

Before anything is printed around them: do both servos spin without end, in both directions? A 180° version can be sent by mistake.

## Steps

1. Turn each servo by hand, without power: a 360° version has no stop. See the [guide](../../../design/wiring/servo-desk-test.md).
2. Connect one servo at a time, without a wheel, as the guide says. It gets its power from 4 AA batteries or the servo regulator, **never from the Pi**.
3. The agent sends slow, fast, forward, back and stop.
4. Find the signal at which each servo stands still, and note it.
5. Measure body, screw holes and horn for the printed parts.

## Done when

- [ ] Both servos spin both ways and stand still at their own neutral signal

## Test

1. One minute in each direction: no stop at 180°.
2. Pull the USB cable while it spins: it stops.
3. Close the control page while it spins: it stops.

## Diary

**2026-12-28**
- The servos arrived, with the M3 screws. By the box they fit the design: 9.4 kg·cm at 4.8 V, 3.0 to 7.2 V, "360°", metal gears. The box gives 0.17 s for 60°, which is 0.25 m/s with our wheels and nothing to push. We calculated with 0.22 m/s.
- The test with power waits for a supply and a few jumper wires. The regulator alone is not enough, because it needs the battery module.
- **Both servos turn all the way round by hand, without a stop** (the user, 14:20). So they are the 360° version.
