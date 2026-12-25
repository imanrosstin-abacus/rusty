# 04 Wire the sensors

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Build the circuit on the breadboard by following `design/wiring/phase-1-sense.md` from task 03. There is no chassis yet, so the breadboard stands in for Rusty.

## Steps

1. Unplug the ESP32 from USB.
2. Connect the wires in the order of the guide.
3. Do the check for shorts from the guide.
4. Plug the ESP32 into the Mac. Unplug it at once if anything gets hot or smells.
5. Send the agent a photo of the finished circuit.

## Done when

- [x] All four sensors are connected as in the guide
- [x] The ESP32 still starts, and nothing gets hot

## Test

1. Watch the serial output as in task 02: the heartbeat still arrives every 10 seconds.
2. Touch the parts after 5 minutes: nothing is hot.

## Diary

**2026-12-25**
- The user wired all four sensors. Photos before power-on showed the LM393 light sensor in place of the KY-018. It was wired correctly, so it was no danger, but it only says light or dark. The user swapped it.
- All 19 wires end where they should. Some rows differ from the guide: movement is in row 22, 5 V in row 25, and the DHT11 in row 28. The wire colors differ too.
- Multimeter: the `+` and `-` rails are not connected, and neither are the SR501's `VCC` and `OUT` to a rail. `OUT` gave one short beep against `+`, which is normal for a capacitor.
- Test 1: pass. After a reset, one start line, then six heartbeats in a minute, and no restarts.
- Test 2: pass. About 4 minutes after power-on, the user touched the parts and nothing was hot.
