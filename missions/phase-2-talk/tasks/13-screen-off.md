# 13 Switch the screen off at night

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Asked for by the user on 2026-12-28, so that the display doesn't wear out: it switches off after Rusty's eyes were closed for 20 minutes.

## Steps

1. rusty-pi shows black and switches the light off, and brings both back when the eyes would open.
2. The user [moves two wires](../../../design/wiring/display.md#with-only-7-wires), because the light is always on now.
3. Install and test it.

## Done when

- [ ] The screen gives no light after 20 minutes of sleep, and Rusty wakes up with open eyes

## Test

1. Dark and quiet for 25 minutes: 5 until the eyes close, 20 until the screen is off.
2. Say "Hey Rusty", pick it up, or switch the light on: the eyes are back within a second or two.

## Diary

**2026-12-28**
- Step 1 is written, and tested without the pin.
- No new wire is needed: `RESET` only has to be high, so it takes over the wire from the red rail, and `LED` gets a pin of the Pi.
- **False movements hold it up.** Since 22:07 on 2026-12-27, the SR501 reports a movement at an exact rhythm, always at second 45 and always a multiple of 2 minutes apart. Each one opens the eyes, and the 20 minutes start again. The signal really comes from the sensor, and lasts 1.22 s like every other one. None of our regular jobs fits. The cause is still open.
- Installed at 00:58, without a voltage drop. GPIO 18 is high while the eyes are shown. **Switching off is not tested on Rusty yet:** until 01:50, false movements opened the eyes after 17 minutes at most.
- **What the false movements are not:** the rhythm kept its phase when rusty-pi started again, so our program doesn't make them. In a recording of 20 minutes, one of them came without Wi-Fi traffic, processor load or writing to the card. The rhythm comes 152 ms earlier every hour, while the clocks of the Pi and the ESP32 go the other way. So a source outside is likely, but not proven.
- To decide it: cover the SR501 for a night. If the rhythm stays, it is electrical or radio, otherwise heat or light.
- Proposed: only two signals within 30 seconds count as movement. All false ones were at least 2 minutes apart. The user decides.
- **It works at night:** by the log, the light went off four times, at 4:30, 5:46, 6:24 and 8:56, for 1 to 11 minutes. False movements ended three of them. Nobody has looked at the screen then.
