# 14 Try the battery modes on Rusty

**Mission:** [Phase 3: Drive](../mission.md)

## Description

[Task 13](13-battery-modes.md) works with a simulated battery. Several of its numbers are estimates, and only the real battery can correct them. Needs [task 08](08-battery.md).

## Steps

1. The user measures the module's I2C pins, then connects [wires 13 and 14](../../../design/wiring/drive.md#wires) with everything off.
2. The agent switches I2C on in the Pi (`dtparam=i2c_arm=on`, needs a restart), checks the number of the group `i2c` against `I2C_GROUP` in `compose.yaml`, and installs the new version.
3. Check at `/battery` that the current is negative on battery and positive while charging, and that the voltage matches a multimeter.
4. Note the voltage every minute from full to low, once. Then correct `LEVELS` in `app/battery.py`.
5. The voice program says why Rusty doesn't move: "low battery" and "charging" now get "My wheels don't answer." Can be done earlier.

## Done when

- [ ] The user likes the eyes on Rusty
- [ ] Rusty knows its three modes on the real battery, and doesn't move in two of them

## Test

1. Plug the charger in and out: the mode follows within 10 seconds.
2. Let the battery run low: the bolts appear, also in a conversation and in the dark, and neither the page nor the voice moves Rusty.
3. Plug in the charger: the usual eyes come back, and Rusty still doesn't move until the cable is out.
4. Drive with a half full battery for 5 minutes: the bolts don't appear by mistake.
5. Note how long Rusty runs from the first bolt until the module switches off.

## Diary

**2026-12-30**
- The version with the battery modes runs on Rusty (20261230-202458). Without I2C it says "unknown", as it should.
- The group `i2c` is number 988 on our Pi, not 994. Corrected in `compose.yaml`. It isn't installed yet, and comes with the next version.
