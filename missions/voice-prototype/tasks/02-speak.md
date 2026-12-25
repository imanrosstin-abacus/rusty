# 02 Let Rusty speak

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Set up the voice project on the Mac, and turn a sentence into sound with Piper. It runs on the Mac itself, so it is free and works without internet.

## Steps

1. Install Python 3.12 with Homebrew. Leave the Python of macOS alone.
2. Create `engineering/dev/voice` with fixed package versions, a README and tests. This Mac has an Intel chip, and `onnxruntime` 1.23.2 is a version that still has a package for it.
3. Speak a sentence with Piper through the speakers, sentence by sentence, so that a long answer starts early.
4. Let the user choose between three English voices.

## Done when

- [ ] One command makes the Mac speak a given sentence
- [ ] The voice is chosen

## Test

1. Run the tests: all pass.
2. Say a 10-word sentence: it is clear, and the log shows how long Piper needed. The design estimates 0.8 seconds on the Pi, so the Mac must be well below that.

## Diary

Nothing yet.
