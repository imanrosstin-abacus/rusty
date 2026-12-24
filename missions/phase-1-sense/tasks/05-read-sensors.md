# 05 Read the sensors on the ESP32

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Add the six sensors to the firmware, at the rates in the [design](../../../design/phase-1-sense.md#what-the-agent-gets-to-know). The ESP32 sends plain readings; rusty-pi works out what they mean.

## Steps

1. Read temperature and air pressure from the BMP280, humidity from the DHT11, and the light level from the analog pin, every 10 seconds.
2. Send touch, tilt and motion at once when they change, and repeat their state every 10 seconds, so that rusty-pi recovers from a missed line. Filter out contact bounce.
3. Report a failed sensor as failed. Never send an old or invented value, and keep the other sensors running.
4. Ignore the SR501 while it warms up, for about a minute after power-on.

## Done when

- [ ] All seven facts from the design arrive as documented JSON lines
- [ ] One failed sensor does not stop the others

## Test

1. Watch the output for a minute: temperature, humidity, pressure and light arrive every 10 seconds with believable values.
2. Cover the light sensor, touch the touch sensor, tip the tilt switch and wave at the SR501: each one shows up, and touch and tilt within a second.
3. With the power off, disconnect the DHT11, then start again: humidity is reported as failed, and the rest keeps arriving.

## Log

Nothing yet.
