# Design

One design doc per phase of the [plan](../plan/plan.md). Each lists the specs, the calculated bottlenecks, the options and what we give up. **Status: second draft of 2026-12-24, for a small direct-drive robot.**

| Phase | Main bottleneck | Chosen design |
| --- | --- | --- |
| [0. Healthy Pi](phase-0-healthy-pi.md) | Voltage drop, SD card | New supply and card, few writes |
| [1. Sense](phase-1-sense.md) | Giving the chat agent facts, not noise | An ESP32 reads the sensors, rusty-pi makes a short summary |
| [2. Talk](phase-2-talk.md) | Delay, and hearing you from a distance | Wake word on the Pi, then Groq for understanding, answering and speaking, with a $9 microphone |
| [3. Drive](phase-3-drive.md) | Door thresholds | 2 servos driving LEGO wheels directly, plus a caster. Control from a web page |
| [4. Self-drive](phase-4-self-drive.md) | Thin legs and stairs | Lidar, drop sensors, 0.2 m/s |
| [5. Be aware](phase-5-be-aware.md) | Finding the person who spoke | Look around with the camera, then lidar |
| [6. Remember people](phase-6-remember-people.md) | Privacy | Ask first, keep face data at home |
| [7. Charge itself](phase-7-charge-itself.md) | Enough power without a cable, and parking precisely | A station with metal contacts, found by camera |

The body and everything that holds it together are in the [mechanical design](mechanical/README.md).

## Whole-system numbers

Run `python3 design/calculations.py` from the project root to get every number again. Inputs marked ASSUMED there are estimates: replace them with measurements as parts arrive.

| Item | Value |
| --- | --- |
| Weight | 1.1 kg estimated, 1.4 kg used in the calculations |
| Size | about 18 × 18 cm, so each deck prints in one piece |
| Speed | 0.2 m/s |
| Battery | 3 cells 18650 in a UPS module, 24 Wh usable with 2600 mAh cells |
| Running time | about 3.1 h parked, 2.3 h driving all the time |
| Charging time | about 2.3 h switched off, 3.5 h switched on, with the ordered 3000 mAh cells |

## How the parts connect

```
3x 18650 in UPS module ─┬─ 5 V 5 A ─ Pi 3B ─ USB ─┬─ ESP32: servos, sensors, stop rules
                        │                         ├─ lidar
                        │                         ├─ USB microphone, USB speaker
                        │                         └─ (camera on its own ribbon cable)
                        └─ battery voltage ─ fuse ─ motor stop switch ─ 5 V 3 A regulator ─ 2 servos
```

- **The ESP32** controls the servos and reads everything that must stop Rusty at once. It works without the Pi.
- **The Pi** runs rusty-pi, reads the lidar and camera, and talks to the network.
- **The servos have their own regulator.** Together with everything else they could draw 5.8 A, more than the 5 A of the module, and their current jumps would disturb the Pi.

All grounds are connected.

## Compromises that affect every phase

| We chose | We give up |
| --- | --- |
| Small and light, servos drive the wheels directly | Speed. 0.2 m/s is slow, about a sixth of walking pace. |
| Two driven wheels and a caster | Grip on door thresholds: 5 mm, not more. |
| No wheel encoders | Rusty can't measure distance by its wheels. The lidar and motion sensor do that. |
| A $9 microphone instead of a $90 array | Rusty hears you only from nearby, not while it speaks, and can't tell where you are. |
| Keep the Pi 3B | Vision is slow, about 1 image a second by estimate ([to be tested](phase-5-be-aware.md#what-the-vision-test-decides)), and mapping needs the development machine. |
| No "follow me", patrol or leak detection | Rusty won't accompany anyone or make rounds. |
