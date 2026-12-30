# Phase 3: Drive

**Goal:** you drive a small Rusty through a room from your phone or the Mac, or by voice, on battery.

**Based on:** [plan, phase 3](../../plan/plan.md#phase-3-drive), [design](../../design/phase-3-drive.md)

## Description

First the software, because it needs no new parts and can be tested with a simulated ESP32. Then the servos on the desk, the battery, and the body. Rusty drives on the floor only when every way of stopping has been tested.

**Not included**
- Seeing obstacles or stairs. That is phase 4, so drive only where you can see Rusty, with the stairs blocked.
- Driving straight. Two servos never run equally fast, and the motion sensor that corrects it comes in phase 4.

## Needed before we start

- Tasks 01 to 05: nothing new.
- Task 06: the two 360° servos, [here](../../logistics/inventory.md) since 2026-12-28.
- Tasks 08 to 12: the battery module and the servo regulator, [here](../../logistics/inventory.md) since 2026-12-29, their battery cells, [on their way](../../logistics/ordered.md), and the parts from task 07.
- New versions go on Rusty only with a [good power supply](../../engineering/deploy/deploy.md#while-the-power-supply-is-weak), because installing makes the voltage drop now.

## Task queue

Tasks run one at a time, from top to bottom. This table is the only place that holds a task's status. See the [rules](../README.md#running-the-queue). Task 07 is the exception: do it whenever you like, because the parts take time to arrive.

| Task | Who | Status |
| --- | --- | --- |
| [01 Let the ESP32 turn the servos](tasks/01-esp32-servos.md) | agent | done |
| [02 Let rusty-pi decide who drives](tasks/02-drive-rules.md) | agent | done |
| [03 Build the control page](tasks/03-control-page.md) | agent | done |
| [04 Move by voice](tasks/04-voice-commands.md) | agent | in progress |
| [05 Write the wiring guide](tasks/05-wiring-guide.md) | agent | in progress |
| [06 Test the servos on the desk](tasks/06-servos-on-desk.md) | user | todo |
| [07 Measure the thresholds and get the missing parts](tasks/07-measure-and-buy.md) | user | todo |
| [08 Run Rusty on battery](tasks/08-battery.md) | user | todo |
| [13 Know the battery mode, and show it](tasks/13-battery-modes.md) | agent | done |
| [14 Try the battery modes on Rusty](tasks/14-battery-modes-on-rusty.md) | user, software by the agent | todo |
| [09 Finish the body and have it printed](tasks/09-body.md) | agent, choices by the user | todo |
| [10 Put Rusty together](tasks/10-assemble.md) | user | todo |
| [11 Calibrate the sensors in the body](tasks/11-calibrate-in-body.md) | user | todo |
| [12 Drive on the floor](tasks/12-first-drive.md) | user | todo |

## Mission test

Run this when every task is done.

**Done when:** Rusty drives a room by remote control on battery, and stops when the connection drops.

1. Drive once around the room from the phone: Rusty follows every button.
2. Turn off the phone's Wi-Fi while driving: Rusty stops within a second.
3. Say "Hey Rusty, turn left": it turns and stops by itself.
4. Drive for 5 minutes: no undervoltage on the Pi.
5. With a low battery: the eyes show lightning bolts, and Rusty does not move until it was charged.

## Open questions

1. **Which body gets printed:** horned or hornless? Needed for task 09.
2. **How far does "move forward" go by voice?** Built with about 20 cm, so that Rusty can't run away. Easy to change in `MOVES` in `rusti-pi/app/drive.py`. To be measured in task 12.
