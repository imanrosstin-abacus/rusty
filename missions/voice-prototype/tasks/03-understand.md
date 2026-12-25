# 03 Understand speech

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Record until the user stops speaking, and let Groq Whisper turn it into text.

## Steps

1. Record from the microphone. macOS asks for permission the first time, so the user must be at the Mac.
2. Stop after 0.6 seconds of silence, or after 15 seconds. openWakeWord includes a small model that tells speech from noise.
3. Send the recording to `whisper-large-v3-turbo`. Never save recordings to disk.
4. Handle no internet, a refused key and the free limits (10 requests a minute, 100 a day) with a spoken sentence.

## Done when

- [x] A spoken sentence appears as text
- [x] Silence is never sent to Groq

## Test

1. Run the tests: all pass, without microphone and internet.
2. The user says 5 different sentences: at least 4 are right. Write down the delay of each.
3. Stay silent for 15 seconds: no request is sent.

## Diary

**2026-12-25**
- The code is written. Test 1: pass, without microphone and internet.
- First try by the user on the Mac: 6 rounds. Four gave text, "Is it dark in here?" three times and "Hey, is this Rusty?" once, 0.25 to 0.47 seconds after sending. The user thinks that this is right, and that the two other rounds were silent. Nothing was sent in those: test 3 passes.
- That was only two different sentences, so test 2 is finished in the first real conversation.
- Test 2 passes in three conversations: about 14 different sentences, all understood. Only "Rusty" was once "Rosty", before Whisper was told the name.
