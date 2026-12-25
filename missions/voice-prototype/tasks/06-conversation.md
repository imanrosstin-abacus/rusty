# 06 Hold a conversation

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Join the parts: idle, wake word, listening, thinking, speaking, and listening again.

## Steps

1. After an answer, listen again without the wake word. Go back to idle after 8 seconds of silence.
2. Do not listen while speaking, because the microphone would hear Rusty.
3. Remember the conversation until it ends. Do not store it.
4. Limits: 20 turns or 5 minutes a conversation, and US$1 a day. Count the use in a file, so that a restart does not reset it.

## Done when

- [ ] Several turns work without repeating the wake word
- [ ] Every limit ends the conversation with a sentence

## Test

1. Run the tests: all pass, including every limit.
2. The user has a conversation of 5 turns with real sensors.
3. Stay silent for 8 seconds: Rusty is idle, and the log shows no more requests.

## Diary

Nothing yet.
