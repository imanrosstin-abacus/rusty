# 04 Keep fixed sentences as sound

**Mission:** [Phase 2: Talk](../mission.md)

## Description

"I have no internet" must work without internet, and Piper takes several seconds on the Pi. So sentences that never change are made once with autumn's voice, and kept.

## Steps

1. Collect the fixed sentences in one place: errors, "Okay, bye!", and the answers to movement commands.
2. Make them once at Groq, and keep them outside git.
3. Use Piper only on the Mac, so that the Pi doesn't have to load it.

## Done when

- [ ] Without internet, Rusty says in its own voice that it has none
- [ ] Fixed sentences need no request to Groq

## Test

1. Run the tests: each fixed sentence has its sound.
2. On the Pi without internet, the sentence is ready within 0.5 seconds.

## Diary

Nothing yet.
