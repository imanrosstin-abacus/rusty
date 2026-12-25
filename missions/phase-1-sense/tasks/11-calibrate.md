# 11 Calibrate temperature and light

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Make the values match the room. The DHT11 is only accurate to ±2 °C and also picks up heat from the electronics, and "dark" depends on the room.

## Steps

1. Place the DHT11 away from the Pi, as it will be on the chassis, and a room thermometer next to it.
2. After 30 minutes, tell the agent what the thermometer shows. Repeat at another time of day.
3. Tell the agent when the lights are on, off, and when it is dusk.
4. The agent sets the temperature correction and the light threshold, writes both in the diary below, and deploys.

## Done when

- [ ] The correction and the threshold are set and deployed

## Test

1. Compare again on another day: `/surroundings` is within 2 °C of the thermometer.
2. Turn the lights off and on: `light` is right both times.

## Diary

**2026-12-25**
- First comparison, before this task has started: the user reports that the DHT11 matches a Google Nest thermometer exactly. The two were about 8 metres apart in the same closed room. The DHT11 showed 23 to 25 °C that afternoon. So no correction is needed for now.
- Still to do: compare with the Pi running next to the DHT11, because its heat can raise the reading, and at another time of day. Then set the light threshold.
