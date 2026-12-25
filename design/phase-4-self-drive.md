# Phase 4: Self-drive

**Goal:** move around a room for 10 minutes without help, a collision or a fall.

## Specs

| Spec | Value |
| --- | --- |
| Speed | 0.2 m/s |
| Obstacles | Stops at least 10 cm before anything the sensors can see |
| Drops | Stops before any edge deeper than 5 cm |

## Calculations: stopping

| Speed | ESP32 decides (0.10 s) | Pi decides (0.25 s) |
| --- | --- | --- |
| **0.2 m/s** | 3 cm | 6 cm |
| 0.4 m/s | 8 cm | 14 cm |

Driving slowly helps a lot: Rusty needs only 3 cm to stop at an edge. Drop sensors that look 6 cm ahead of the wheels leave a good margin.

## Calculations: what the lidar sees

| Distance | Points on a person's leg | Points on a 3 cm chair leg |
| --- | --- | --- |
| 1 m | 9 | 2 |
| 3 m | 3 | 1, sometimes none |

**Thin legs are the bottleneck.** Rusty sees them reliably only from about 1 m. At 0.2 m/s that is still 5 seconds of warning.

## Options

| | Option | For | Against |
| --- | --- | --- | --- |
| Obstacles | Several VL53L1X distance sensors | Cheap start | Narrow view; we would still buy the lidar for phase 5 |
| | **Lidar now, plus the HC-SR04 in front (chosen)** | Sees all around; used again in phase 5. Sound sees glass, which the lidar misses. | About $100 |
| Drops | TCRT5000 | Owned | Works only within a few centimetres and is fooled by dark floors |
| | **2x VL53L0X pointing down and forward (chosen)** | Measures the distance. Reaches about 80 cm on grey surfaces indoors; we need about 20 cm | About $8 for both |
| | 2x VL53L1X | Longer range, which we don't need here | About $50 for both |
| Position | Wheel encoders | Common | Servos have none |
| | **Lidar and motion sensor (chosen)** | Not fooled by slipping wheels | More computing |

## Design

- Both VL53L0X have the same address, so each gets its own I2C bus on the ESP32. No multiplexer needed.
- **Stop rule on the ESP32:** stop when the floor is 5 cm further away than expected, when the HC-SR04 sees something within 15 cm, or **when a sensor does not answer**.
- **Path rule on the Pi:** use the lidar to choose the free direction, and keep 10 cm from everything.
- The motion sensor (LSM6DSOX) keeps Rusty straight, because the two servos never run equally fast. Use it to notice level lifts too, which the tilt switch of phase 1 does not notice reliably.

## Compromises

- The lidar sees one flat slice, about 15 cm above the floor. Toys, cables and shoes below it are missed. The HC-SR04 catches some, and a printed bumper softens the rest at this low speed.
- Rusty does not know which room it is in until phase 5.

## Tests

1. On a table with someone ready to catch it: it stops at every edge, 20 out of 20 times, straight and diagonal.
2. Then at the top of real stairs, with a cord attached.
3. Obstacles: white wall, black bag, chair leg, glass door, curtain. Note which ones fail.
4. Unplug one sensor: Rusty refuses to drive.

## Sources

[VL53L0X](https://st.com/en/product/vl53l0x.html), [RPLIDAR C1 data sheet](https://files.waveshare.com/wiki/RPLIDAR-C1/SLAMTEC_rplidar_datasheet_C1_v1.0_en.pdf)
