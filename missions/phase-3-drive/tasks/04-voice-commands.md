# 04 Move by voice

**Mission:** [Phase 3: Drive](../mission.md)

## Description

The language model already picks commands from a fixed list, but Rusty answers that it can't drive yet. Now rusty-pi carries them out.

## Steps

1. Send the command to rusty-pi, which moves a short, fixed distance and stops by itself.
2. **"Wait wait wait" and "Hey Rusty" stop the wheels at once,** also without internet.
3. Rusty says what it does only if rusty-pi accepted the command.

## Done when

- [ ] Rusty moves by voice, never further than the fixed distance, and stops on a word

## Test

1. With the simulated ESP32: each command gives the right movement and ends by itself.
2. Interrupt a movement with "wait wait wait": the speeds are 0 within a second.
3. Ask for something that is not on the list: nothing moves.
4. Repeat test 2 on the real Rusty in task 12, because the servos make noise.

## Diary

Nothing yet.
