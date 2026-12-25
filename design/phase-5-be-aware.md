# Phase 5: Be aware

**Goal:** Rusty knows what is around it, and can act on it. "Come closer" brings it to the person who said it.

## What "aware" means here

| Rusty knows | From |
| --- | --- |
| Free space and obstacles all around | Lidar, 10 times a second |
| Edges and things right in front | Drop sensors and HC-SR04 from phase 4 |
| Whether a person is there, and where | Camera and lidar (legs) |
| Temperature, humidity, light, being picked up | Sensors from phase 1 |
| Which room it is in | A map of the floor (second step) |

This extends the `/surroundings` summary from [phase 1](phase-1-sense.md), which the chat agent already gets with every message. "What's around you?" then gets a real answer.

## Specs

| Spec | Value |
| --- | --- |
| Come closer | From up to 3 m away, if the microphone hears you there. Stops 0.8 m from the person |
| Speed | 0.2 m/s |
| Time | Under 20 s from 3 m |
| Map | 15 × 15 m, squares of 5 cm |

## How "come closer" works

1. Rusty looks where its camera already points. If nobody is there, it turns a quarter and looks again, up to all four directions.
2. When the camera sees a person, the lidar finds their legs and gives the distance.
3. Rusty drives there, with the lidar keeping track of the legs.
4. It stops at 0.8 m, or earlier if something is in the way. Then it says what is blocking it.
5. If it finds nobody, it asks "Where are you?" and does not move.

The stop rules on the ESP32 always win over this.

## Calculations

- **Searching replaces voice direction.** A plain microphone can't tell where you are. The wide camera sees 102°, so four looks cover the whole circle. Each extra look costs about 2 s, so 6 s at worst.
- **The microphone and the lidar limit the distance.** A leg gets about 9 lidar points at 1 m, 3 at 3 m and 2 at 5 m. That is why the spec stops at 3 m.
- **Speed is the price of the small servos.** Driving from 3 m to 0.8 m takes 11 s, after the search. Rusty says "Coming!" so that the wait is clear.
- **The Pi 3B should be fast enough for vision,** but we have not measured it. At an estimated 1.25 images a second Rusty moves 16 cm between images. The person stands still and the lidar covers the time in between.
- **One image may take up to 1.3 s.** With the longest search, "come closer" then still takes under 20 s from 3 m.
- While turning, the lidar picture smears: 16 cm at 3 m when turning 30° a second, 47 cm at 90°. Rusty stops turning before it looks for legs, and turns slowly while mapping.

## Options

| | Option | For | Against |
| --- | --- | --- | --- |
| Surroundings | **RPLIDAR C1 (chosen)** | Already there from phase 4 | None |
| | Camera only | Cheaper | Poor distances, looks one way, fails in the dark |
| Finding a person | Lidar only | No camera needed | Chair legs look like legs |
| | **Lidar and camera (chosen)** | Each covers the other's mistakes | More software |
| Camera | **Module 3 Wide (chosen)** | Four looks cover the whole circle | Mail order while the local shop is out of stock |
| | Module 3 standard, $36.45 | In stock locally | Needs six looks for the circle, and cuts off faces when close |
| Vision runs on | **Pi 3B (chosen)** | Works without the development machine | Must be tested: 1 GB of memory is tight |
| | Development machine | Fast | Must be on |
| Mapping | **Development machine makes the map, the Pi uses it (chosen)** | Better tools, more memory | Must be on while mapping |

## What the vision test decides

[Task 12 of phase 1](../missions/phase-1-sense/tasks/12-vision-test.md) runs small models on the Pi 3B with saved photos, before we buy the camera. "Passes" means at most 1.3 s per image, a person found in 18 of 20 photos, at least 100 MB of memory left, and no undervoltage or overheating.

| Result on the Pi 3B | Design | Plan and shopping |
| --- | --- | --- |
| **Passes** | Stays as it is. The measured speed replaces 1.25 images a second | Buy the camera when phase 5 starts |
| **Passes, at 3 images a second or more** | Also look while driving, at most 7 cm between images, so that Rusty notices if the person moves. Following stays out | The same |
| **A little too slow: 1.3 to 3 s per image** | Rusty looks only while it stands still, and drives by lidar alone. "Come closer" takes up to 27 s instead of 20 s, if the user accepts that. Otherwise one of the next rows | The same |
| **Too slow or too little memory with the voice loaded, but passes alone** | Pause the wake word and the voice while Rusty searches. It says "Coming!" first, and can't be called or stopped by voice until it arrives. The button and the ESP32 stop rules still work | The same |
| **Too slow or too little memory even alone** | Vision moves to the development machine: the Pi sends single images over Wi-Fi, which stay at home. If that machine is off, Rusty says that it can't look for anyone | The camera stays. The user chooses between this and a Pi 5 |
| **The same, and Rusty should work without the Mac** | A Pi 5 replaces the Pi 3B. Check the battery module (up to 5 A), the running time, the cooling, the camera cable and the mounting holes again | Pi 5, $156.85, a power supply for the desk and probably a different camera cable. Phases 0, 3 and 5 change |
| **Fast enough, but misses people** | First 640 pixels or a bigger model, if it stays under 1.3 s. If not: come closer from 2 m instead of 3, or one of the two rows above | Depends on that choice |
| **Undervoltage or overheating** | No choice about vision yet. Fix the power or add a heat sink, then test again | Phase 0 is open again |

The test does not show how the real camera sees: its pictures are wider and may be darker than those of a phone. Test 1 below repeats it with the camera.

## Order of work

1. Lidar data in `/surroundings`, with no map. Enough for "come closer" and "what's around you?"
2. The map, with room names that you give. Enough for "which room are you in?" and later "go to the kitchen".

## Compromises

- No following: if you walk away, Rusty finishes at the place where you were, or asks where you are.
- The lidar sees one flat slice, about 15 cm above the floor. Table tops and things on the floor need the other sensors.
- With several people in the room it doesn't know who spoke. It goes to the nearest one. The microphone array would solve this.

## Tests

1. "Come closer" from 1, 2 and 3 m, from the front, side and back: 9 out of 10 end 0.6 to 1.0 m from the person.
2. The same with a chair in between: it goes around or explains why it stopped.
3. An empty room with a radio playing: it does not drive to the radio.
4. Map one floor twice: room sizes agree within 10 cm, and with a tape measure.

## Sources

[RPLIDAR C1 data sheet](https://files.waveshare.com/wiki/RPLIDAR-C1/SLAMTEC_rplidar_datasheet_C1_v1.0_en.pdf), [current draw](https://waveshare.com/wiki/RPLIDAR_C1), [camera data](https://datasheets.raspberrypi.com/camera/sensor-assembly-product-brief.pdf), [person detection on edge devices](https://www.codeproject.com/Articles/5281997/Real-time-AI-Person-Detection-on-Edge-Devices-Test) (an older 32-bit test, so measure it again)
