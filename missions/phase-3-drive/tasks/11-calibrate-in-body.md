# 11 Calibrate the sensors in the body

**Mission:** [Phase 3: Drive](../mission.md)

## Description

The light sensor and the DHT11 get a new place, so their values change. "Dark" was [set](../../phase-1-sense/tasks/11-calibrate.md) with the sensor on the desk.

## Steps

1. Read the light with the ceiling light on, with only a dim light, and at daylight. Dim light should count as dark, as the user wants.
2. Do it with the display on, green and dark blue: its light must not change the result.
3. Compare the temperature with a room thermometer after an hour with Rusty running.
4. Turn the motion sensor back to the room, if Rusty should notice people again.

## Done when

- [ ] `dark`, `bright` and the temperature are right with the sensors in the body

## Test

1. Turn the ceiling light off and on: `/surroundings` is right both times.
2. The temperature is within 2 °C of the thermometer.

## Diary

Nothing yet.
