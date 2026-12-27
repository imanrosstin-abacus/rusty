# Phase 1: Sense

**Goal:** Rusty knows the conditions around it, and can sum them up for a chat agent.

**Based on:** [plan](../../plan/plan.md#phase-1-sense), [design](../../design/phase-1-sense.md)

## Description

An ESP32 reads four sensors and sends the readings over USB. rusty-pi stores them, works out what they mean, and offers a short summary at `/surroundings`.

Tasks 01 to 09 need only the Mac, the ESP32 and the sensors, so they can start before the Pi has its new power supply. The Pi comes in at task 10.

Task 12 is an extra that sensing does not need. It uses the healthy Pi to find out early whether it is fast enough for phase 5, before anything is bought for that.

**Not included**
- The chat agent, its `get_history` tool, and speaking when something happens: these come with [phase 2](../../design/phase-2-talk.md). This mission delivers what they build on: `/surroundings`, `/readings` and the event sentences.
- Air pressure: the BMP280 needs soldering, so the user left it out.
- Touch: the TTP223B was lost when this mission was planned. It was found on 2026-12-26, and its [original plan](../../design/phase-1-sense.md#the-touch-sensor-found-again) is kept in the design.
- The other pins in the design's wiring table, such as servos and distance sensors: phases 3 and 4.

## Needed before we start

- Two ESP32 boards, breadboards and the sensor kit: [owned](../../logistics/inventory.md). One ESP32 is enough; the other is a spare.
- A USB hub or adapter to connect the ESP32 to the Mac: the user has one.
- 20 jumper wires: owned. The wiring needs 19.
- Before task 10: the new power supply, still on the wishlist, and phase 0 done.
- Before task 12: 30 photos, taken with a phone near the floor.
- Before task 11: a room thermometer. The user has a Google Nest.

## Task queue

Tasks run one at a time, from top to bottom. This table is the only place that holds a task's status. See the [rules](../README.md#running-the-queue).

| Task | Who | Status |
| --- | --- | --- |
| [01 Check the parts](tasks/01-check-parts.md) | user | done |
| [02 Set up the ESP32 firmware project](tasks/02-firmware-project.md) | agent | done |
| [03 Write the wiring guide](tasks/03-wiring-guide.md) | agent | done |
| [04 Wire the sensors](tasks/04-wire-sensors.md) | user | done |
| [05 Read the sensors on the ESP32](tasks/05-read-sensors.md) | agent | done |
| [06 Receive the readings in rusty-pi](tasks/06-receive-readings.md) | agent | done |
| [07 Store the readings](tasks/07-store-readings.md) | agent | done |
| [08 Summarize the surroundings](tasks/08-surroundings.md) | agent | done |
| [09 Detect events](tasks/09-events.md) | agent | done |
| [10 Connect the ESP32 to Rusty](tasks/10-connect-to-pi.md) | agent | in progress |
| [12 Test vision on the Pi](tasks/12-vision-test.md) | agent, photos by the user | todo |
| [11 Calibrate temperature and light](tasks/11-calibrate.md) | user | done |

## Mission test

Run this on Rusty when every task is done.

**Done when:** `/surroundings` gives a correct summary, and it reacts when someone picks Rusty up.

1. Unplug the ESP32: within 60 seconds the summary says `unknown`, and it recovers when plugged in.
2. Turn the lights off and on: `/surroundings` says `dark`, then `bright`. The design asks the chat agent "is it dark?"; repeat it that way in phase 2.
3. Pick Rusty up: within a second `being_held` is `true`, and the log shows a sentence. Until the chassis exists, pick up the breadboard.
4. Walk past while it stands still: `last_motion_s` starts again from 0, and counts up when nothing moves.
5. Leave it running for a day: `/readings` has no gaps longer than 2 minutes, and `/health` still answers.

## Open questions

1. **Picking up:** the tilt switch notices tipping, but level lifts not reliably: at most 1 of 5 in the first test of task 09, and at least 4 of 5 in the second. It hung on loose wires both times, so repeat this once it is fixed to the chassis. **Decided 2026-12-25:** the user finds the tilt switch good enough, so there is no vibration sensor. The motion sensor of phase 4 can improve it later.
2. **Resistors:** the wishlist has 1 kΩ resistors under phase 1, but only the HC-SR04 needs them, in phase 4. Move them there?
