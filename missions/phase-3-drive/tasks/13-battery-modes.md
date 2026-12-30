# 13 Know the battery mode, and show it

**Mission:** [Phase 3: Drive](../mission.md)

## Description

Asked for by the user on 2026-12-29: eyes with an electricity symbol, always shown while the battery is low, and no moving then. Rusty has three modes: charging, low battery and operational. This task is the software, tested with a simulated battery. [Task 14](14-battery-modes-on-rusty.md) tries it with the real one.

How it works: [design, battery modes](../../../design/phase-3-drive.md#battery-modes).

## Steps

1. Read the battery module's chip, and decide on the mode.
2. Draw the eyes with a lightning bolt, and show them before everything else while the battery is low.
3. Let nothing move while the battery is low or charging, neither from the page nor by voice.
4. Tell the mode in `/health`, `/battery` and `/surroundings`. Without a battery module, everything stays as it was.

## Done when

- [x] Each mode does what the design says, with a simulated battery

## Test

1. Automatic tests: a dip of the voltage, a short charge, a loose wire and a missing module each give the right mode.
2. A low battery while Rusty drives: the wheels stop, from the page and by voice, and a held button doesn't start them again after charging.
3. The eyes show the bolts also in a conversation, when picked up, and when the screen was off.

## Diary

**2026-12-29**
- **All tests pass, with a simulated battery and a pretend chip.** Nothing is tested on the real module, because the cells are not here yet.
- In a conversation the bolts stay, but the eyes are green around them. Otherwise nobody could see that sound leaves Rusty.
- "Always" includes the night: a low battery switches the screen on again. It lasts under an hour, so the display hardly wears.
- Not driving while charging was already in the [design](../../../design/phase-3-drive.md#how-to-charge).
- Only the charger ends a low battery. When the motors stop, the voltage rises again, although the battery is not fuller.
- Not installed on Rusty yet.
