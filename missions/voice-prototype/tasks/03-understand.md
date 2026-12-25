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

- [ ] A spoken sentence appears as text
- [ ] Silence is never sent to Groq

## Test

1. Run the tests: all pass, without microphone and internet.
2. The user says 5 different sentences: at least 4 are right. Write down the delay of each.
3. Stay silent for 15 seconds: no request is sent.

## Diary

Nothing yet.
