# 02 Let rusty-pi decide who drives

**Mission:** [Phase 3: Drive](../mission.md)

## Description

The control page and the voice use one path to the wheels, with the same limits.

## Steps

1. Keep the current command, and send it to the ESP32 10 times a second.
2. Stop when no new command arrives for 300 ms.
3. Ask for a PIN, slow down guessing, and let only one person drive at a time. The PIN lives outside git, like the Groq key.
4. Stop always works, for everyone and without the PIN.
5. The simulated ESP32 shows the speed of both servos.

## Done when

- [x] Nothing moves without a fresh command from someone who may drive

## Test

1. Automatic tests: silence, a wrong PIN, a second driver and an unplugged ESP32 each end in a stop.
2. `/health` and the readings work as before while someone drives.

## Diary

**2026-12-27**
- Everything that drives goes through one place, `app/drive.py`. Commands go to the ESP32 20 times a second instead of 10: it stops after 200 ms, so at 10 one late command would make Rusty stutter.
- After a stop, everyone must let go of the buttons before Rusty moves again. The same goes for a page that has just opened, and after the ESP32 was unplugged. Otherwise a held button would start Rusty again at once.
- Someone else can take over 3 seconds after the last movement.
- The PIN needs 6 digits, and an address waits a minute after 5 wrong ones.
- **All tests pass** with the simulated ESP32, which now stops after 200 ms like the real one: silence, a wrong PIN, a second driver, a closed page, the stop button and a missing ESP32.
- Not on Rusty yet, and not tried with the real ESP32. It goes there with the control page.

