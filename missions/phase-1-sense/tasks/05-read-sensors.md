# 05 Read the sensors on the ESP32

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Add the three sensors to the firmware, at the rates in the [design](../../../design/phase-1-sense.md#what-the-agent-gets-to-know). The ESP32 sends plain readings; rusty-pi works out what they mean.

## Steps

1. Read temperature and humidity from the DHT11, and the light level from the KY-018 on the analog pin, every 10 seconds.
2. Send tilt at once when it changes, and repeat its state every 10 seconds, so that rusty-pi recovers from a missed line. Filter out contact bounce.
3. Report a failed sensor as failed. Never send an old or invented value, and keep the other sensors running.

## Done when

- [ ] All four facts from the design arrive as documented JSON lines
- [ ] One failed sensor does not stop the others

## Test

1. Watch the output for a minute: temperature, humidity and light arrive every 10 seconds with believable values.
2. Cover the light sensor and tip the tilt switch: both show up, and tilt within a second.
3. With the power off, disconnect the DHT11, then start again: temperature and humidity are reported as failed, and the rest keeps arriving.

## Diary

Nothing yet.
