# 01 Make listening lighter

**Mission:** [Phase 2: Talk](../mission.md)

## Description

While Rusty speaks, listening takes about 89 % of one core on the Pi. It keeps up, but playing the sound and receiving it from Groq come on top. This makes room for them.

## Steps

1. Measure on the Pi which parts take the time: the echo filter, the search for the delay, the shared part of the word models, and each word.
2. Speed up the slowest ones. First ideas: the echo filter with smaller numbers (`complex64`), and one shared model for waiting and interrupting.
3. Run `speed-test.sh speaking` before and after.

## Done when

- [ ] Listening while speaking takes at most 65 % of one core on the Pi

## Test

1. `engineering/qa/pi-voice-speed/speed-test.sh speaking`: at most 65 % of one core, all 8 interruptions heard, none without a reason.
2. The voice tests pass, and the echo is removed as well as before.

## Diary

Nothing yet.
