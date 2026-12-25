# 05 Listen for the wake word

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Rusty listens all the time, but nothing leaves the Mac before it hears "Hey Jarvis". openWakeWord does this on the Mac itself.

## Steps

1. Detect "Hey Jarvis" with the ready-made model. Its license allows only non-commercial use, which fits this project.
2. Play a short sound when it is heard, so that the user knows Rusty is listening.
3. Log every detection with its score, to choose the threshold.

## Done when

- [ ] The wake word is heard, and nothing else reaches Groq

## Test

1. Run the tests: all pass, with recorded or generated samples.
2. The user says it 10 times from 1 metre: at least 9 are heard.
3. Ten minutes of normal talking: no detection.

## Diary

Nothing yet.
