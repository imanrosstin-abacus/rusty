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

- [x] The correction and the threshold are set and deployed

## Test

1. Compare again on another day: `/surroundings` is within 2 °C of the thermometer.
2. Turn the lights off and on: `light` is right both times.

## Diary

**2026-12-25**
- First comparison, before this task has started: the user reports that the DHT11 matches a Google Nest thermometer exactly. The two were about 8 metres apart in the same closed room. The DHT11 showed 23 to 25 °C that afternoon. So no correction is needed for now.
- Still to do: compare with the Pi running next to the DHT11, because its heat can raise the reading, and at another time of day. Then set the light threshold.

**2026-12-27**
- **Light, in the evening:** 2275 to 2425 with the ceiling light on (49 readings), 4059 to 4095 with only ambient light (12 readings). 4095 is the most the sensor can read, so it can't tell ambient light from darkness. That would need another resistor. During the day it read about 1550.
- **The limit is 3250, in the middle.** So "dark" means that the ceiling light is off. The old limit of 2500 was only 75 above the highest value with the light on.
- **Temperature:** no correction. The user: "let's assume temp sensor is calibrated already". Next to the running Pi it shows 22 to 23 °C.
- The limit is on the Pi since 18:48. `/surroundings` said `dark` with the ceiling light off. Test 2: pass.
- A dimmer light read about 3090, just "bright". The user: "That was border line. and I want dimmer lights to be considered dark! so looks good!" So the limit stays.
- Test 1, on another day, is dropped with the temperature correction.
