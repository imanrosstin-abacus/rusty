# 05 Hold a conversation with recorded questions

**Mission:** [Phase 2: Talk](../mission.md)

## Description

The whole program runs on the Pi, with computer-made questions instead of a microphone. This shows the real delay before the microphone is here.

## Steps

1. Feed recorded questions into the program: the wake word, two questions, an interruption, and a goodbye.
2. Measure each step of the delay, memory and temperature.

## Done when

- [x] The delay on the Pi is in the design, in place of the estimate

## Test

1. Five conversations: every answer starts within 3 seconds, the interruption works, and memory stays above 100 MB free.

## Diary

**2026-12-27**
- Done with real questions instead of recorded ones, because the user connected a USB microphone.
- 6 conversations with 11 answers. **From the moment that Rusty noticed the end of a question: 0.9 to 1.9 seconds, usually 1.2.** With the 0.6 seconds of silence before that, about 1.8 seconds, well within 3.
- The last conversation, with the real sensors: speech to text 0.34 s, answer 0.26 s, voice 0.57 s on average. The user: "Convo looks good! the sensor awareness is working just fine".
- Interrupting worked with both words. At least 361 MB of memory stayed free, and the Pi stayed below 60 °C.
