# 08 Summarize the surroundings

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Add `GET /surroundings`, the short summary that the chat agent will get with every message. rusty-pi turns readings into meaning here: trends, and words such as "dark". The fields are in the [design](../../../design/phase-1-sense.md#how-it-reaches-the-agent).

## Steps

1. Return the fields from the design. Add air pressure, its trend and the last touch, which the design lists as facts but leaves out of its example.
2. Work out the 30-minute changes from the stored readings, so that they survive a restart. With less than 30 minutes of history, the change is `unknown`.
3. Report any value older than 60 seconds as `unknown`, including `being_held`.
4. Show the local time. The container runs in UTC, so set the time zone in `compose.yaml`.
5. Keep the light threshold and the temperature correction as settings. Task 11 finds their values.
6. Add tests for trends, old values and missing sensors, and describe the endpoint in the README.

## Done when

- [ ] The summary has every fact from the design and stays near 100 tokens
- [ ] Old or missing values are `unknown`, never a guess

## Test

1. Run the tests: all pass.
2. With the real ESP32 on the Mac, cover the light sensor: `light` changes to `dark` within 10 seconds, and back when uncovered.
3. Unplug the ESP32: within 60 seconds every sensor value is `unknown`. Plug it in: the values return.

## Log

Nothing yet.
