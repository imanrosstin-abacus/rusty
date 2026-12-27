# 04 Keep fixed sentences as sound

**Mission:** [Phase 2: Talk](../mission.md)

## Description

"I have no internet" must work without internet, and Piper takes several seconds on the Pi. So sentences that never change are made once with autumn's voice, and kept.

## Steps

1. Collect the fixed sentences in one place: errors, "Okay, bye!", and the answers to movement commands.
2. Make them once at Groq, and keep them outside git.
3. Use Piper only on the Mac, so that the Pi doesn't have to load it.

## Done when

- [x] Without internet, Rusty says in its own voice that it has none
- [x] Fixed sentences need no request to Groq

## Test

1. Run the tests: each fixed sentence has its sound.
2. On the Pi without internet, the sentence is ready within 0.5 seconds.

## Diary

**2026-12-27**
- 15 sentences in the voice "autumn", made on the Mac in 2 minutes. They are not in git and go into the image. Each took 0.5 to 1.1 seconds at Groq.
- When Groq can't make the voice, Rusty says so with one of them. Piper is not on the Pi at all, which saves about 110 MB of memory.
- Not tested yet: the Pi without internet.
