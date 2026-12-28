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

**2026-12-27**
- Built. rusty-pi knows four movements, each with a fixed speed and time: 1.5 s forward or back, and 0.9 s for a turn, at 60 %. By calculation that is 20 cm and a quarter turn. Measure it on the floor.
- The voice needs the PIN as well, otherwise anyone on the Wi-Fi could move Rusty without it. It reads the same file.
- The model is told to remember its commands, not only the words. Otherwise it could say "Turning left" the next time without turning.
- "Hey Rusty" stops the wheels at any time, also when someone drives with the page. "Wait wait wait" stops them while Rusty speaks, moves or listens in a conversation.
- "Come closer": Rusty can't see where someone is, so it asks them to come.
- **Tests 1 and 3, without a microphone: pass.** With the simulated ESP32, the wheels turned for 1.51 s and 0.92 s and stood still afterwards. A stop after 0.4 s worked at once, and a wrong PIN or an unknown command moved nothing.
- Next: make the sound of the new sentences, ask the real model, and test 2 with a real voice.
- The real model chose the right command for 22 of 23 questions, also for "Again.". But "Drive to the kitchen." moved Rusty forward, 5 times out of 5. Now there is a command for goals, `go_to_place`, and Rusty answers that it can't find its way there yet.
- **Asked again after the fix:** 15 of 15 right, also "Go to the door." and "Then just drive forward.". On the Mac, typed commands turned the simulated wheels for the planned time.
- Left: test 2 with the voice of the user, on the Mac with the simulated ESP32.
