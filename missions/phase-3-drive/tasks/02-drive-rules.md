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

- [ ] Nothing moves without a fresh command from someone who may drive

## Test

1. Automatic tests: silence, a wrong PIN, a second driver and an unplugged ESP32 each end in a stop.
2. `/health` and the readings work as before while someone drives.

## Diary

Nothing yet.
