# 05 Read the sensors on the ESP32

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Add the four sensors to the firmware, at the rates in the [design](../../../design/phase-1-sense.md#what-the-agent-gets-to-know). The ESP32 sends plain readings; rusty-pi works out what they mean.

## Steps

1. Read temperature and humidity from the DHT11, and the light level from the KY-018 on the analog pin, every 10 seconds.
2. Send tilt and movement at once when they change, and repeat their state every 10 seconds, so that rusty-pi recovers from a missed line. Filter out contact bounce.
3. Report a failed sensor as failed. Never send an old or invented value, and keep the other sensors running.
4. Ignore the SR501 for the first minute after power-on, while it warms up. Report movement as failed until then, with the reason.

## Done when

- [x] All five facts from the design arrive as documented JSON lines
- [x] One failed sensor does not stop the others

## Test

1. Watch the output for a minute: temperature, humidity and light arrive every 10 seconds with believable values.
2. Cover the light sensor and tip the tilt switch: both show up, and tilt within a second.
3. A minute after power-on, wave at the SR501: movement shows up. Then leave the room for 2 minutes: it reports no movement.
4. With the power off, disconnect the DHT11, then start again: temperature and humidity are reported as failed, and the rest keeps arriving.

## Diary

**2026-12-25**
- Firmware 0.2.0 reads all four sensors. It builds without warnings, and it is on the ESP32.
- Temperature and humidity: 24 °C and 34 to 36 %, 31 readings in 5 minutes, none failed.
- Tilt: works. 1 at rest, 0 when tipped. All three tips showed up.
- Movement: works. Nothing for 143 seconds while the user was away, then signals again. They are pulses of about 1.2 seconds, so the SR501's jumper may be on `L` instead of `H`.
- Light: did not work at first. It read 0 all the time. The user covered it for only a couple of seconds, which the reading every 10 seconds can miss, so covering is not tested yet. The user is checking the wires of the KY-018.
- Light, second test: still 0 while the sensor was covered for 30 seconds, so bright light is not the cause. A photo shows the three wires on the right pins. Next: measure the KY-018 with a multimeter.
- The user found the KY-018's ground wire and signal wire loose and fixed both. Light still read 0, uncovered and covered.
- With the wire of pin 34 moved to the `+` rail, light read 4095. So pin 34, its wire and the firmware work, and the fault is in the KY-018 or its three wires.
- Measured on the KY-018: 3.27 V on the middle pin, 0 V on `S` and on `-`. The user then swapped the wires of `S` and `-`.
- **Light: works now.** 0 uncovered, 4095 while covered, 0 again. So the labels `S` and `-` are swapped on our KY-018, and dark gives a high number. Dim light gives steady values in between: about 675 slightly dimmed, about 1350 darker.
- Opening the serial port on the Mac can reset the ESP32. Movement is then `null` for a minute.
- Test 1 and 2: pass, see above.
- Test 3: pass. Without its signal wire, the DHT11 was reported as `no answer`, and light, tilt and movement kept arriving. With the wire back it read 25 °C and 37 % at once.
