# 08 Summarize the surroundings

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Add `GET /surroundings`, the short summary that the chat agent will get with every message. rusty-pi turns readings into meaning here: trends, and words such as "dark". The fields are in the [design](../../../design/phase-1-sense.md#how-it-reaches-the-agent).

## Steps

1. Return the fields from the design.
2. Work out the 30-minute changes from the stored readings, so that they survive a restart. With less than 30 minutes of history, the change is `unknown`.
3. Report any value older than 60 seconds as `unknown`, including `being_held`. `last_motion_s` counts from the last movement seen, so there only the sensor's own state must be fresh. If no movement is stored, it is `none`.
4. Show the local time. The container runs in UTC, so set the time zone in `compose.yaml`.
5. Keep the light threshold and the temperature correction as settings. Task 11 finds their values.
6. Add tests for trends, old values and missing sensors, and describe the endpoint in the README.

## Done when

- [x] The summary has every fact from the design and stays near 100 tokens
- [x] Old or missing values are `unknown`, never a guess

## Test

1. Run the tests: all pass.
2. With the real ESP32 on the Mac, cover the light sensor: `light` changes to `dark` within 10 seconds, and back when uncovered.
3. Unplug the ESP32: within 60 seconds every sensor value is `unknown`. Plug it in: the values return.

## Diary

**2026-12-25**
- The older temperature is an average of 5 minutes, because the DHT11 jumps by a degree.
- `dark` starts at 2500 for now. An open sensor gave 0 to 1350 in the room, and a covered one 4095. Task 11 sets the final value.
- The time zone is America/Toronto, where the user is.
- Test 1: pass, 72 tests.
- Tests 2 and 3, with the real ESP32: pass. `light` went to `dark` at the first reading after covering (4095) and back to `bright` after uncovering (1130). Unplugged for 99 seconds, every value was `unknown` within 61 seconds, and all came back. Movement took a minute longer, because the SR501 warms up.
- The 30-minute change is tested only automatically so far.
