# 02 Let Rusty speak

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Set up the voice project on the Mac, and turn a sentence into sound with Piper. It runs on the Mac itself, so it is free and works without internet.

## Steps

1. Install Python 3.12, only in the voice folder. Leave the Python of macOS alone.
2. Create `engineering/dev/voice` with fixed package versions, a README and tests. This Mac has an Intel chip, and `onnxruntime` 1.23.2 is a version that still has a package for it.
3. Speak a sentence with Piper through the speakers, sentence by sentence, so that a long answer starts early.
4. Let the user choose between three English voices.

## Done when

- [x] One command makes the Mac speak a given sentence
- [x] The voice is chosen

## Test

1. Run the tests: all pass.
2. Say a 10-word sentence: it is clear, and the log shows how long Piper needed. The design estimates 0.8 seconds on the Pi, so the Mac must be well below that.

## Diary

**2026-12-25**
- Checked that every package has a version for an Intel Mac with Python 3.12.
- The code is written, and its 6 tests pass on Linux with a pretend voice. The user approved the plan, and installing Python 3.12 and the voices.
- Homebrew has no ready-made Python 3.12 for Intel Macs, and would also upgrade OpenSSL. Not installed. `setup.sh` now gets a ready-made Python with `uv` instead, inside the voice folder. Tested on Linux.
- Set up on the Mac: all in the voice folder, about 570 MB with the voices. The tests pass, and three voices played without errors. `python3` and Homebrew did not change.
- The user asked for a female voice, so Amy, HFC and Jenny are compared with Lessac.
- **The user chose HFC, `en_US-hfc_female-medium`.**
- Test 2: pass. The first sound of an 11-word sentence came after 0.18 seconds on the Mac, after loading. The Pi is much slower, so this says little about the 0.8 seconds in the design.
