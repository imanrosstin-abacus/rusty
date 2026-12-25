# 09 Detect events

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Notice when Rusty is picked up, or when the temperature drops fast, and choose a fixed sentence for it. Rusty has no speaker until phase 2, so for now the sentence goes to the log.

## Steps

1. Detect the two events. The DHT11 is coarse, so choose a temperature drop that its normal jumps can't reach. Picked up is handled as soon as the line arrives, not at the next batch.
2. Pick a fixed sentence for each event, without a language model.
3. Allow at most one sentence every 10 minutes, across all events. The summary still updates every time.
4. Keep the output in one place, so that phase 2 can send it to the speaker instead of the log.
5. Add tests, including the 10-minute limit.

## Done when

- [ ] Both events are detected and have a sentence
- [ ] The 10-minute limit works

## Test

1. Run the tests: all pass.
2. With the real ESP32, tip the breadboard: within a second the log shows the sentence, and `/surroundings` says `"being_held": true`.
3. Do it again at once: `being_held` changes, but there is no second sentence.
4. Lift the breadboard while keeping it level, 5 times. Write down how often it is noticed: a tilt switch may miss this. If it does, ask the user whether to add the SW-420 vibration sensor we own.

## Diary

Nothing yet.
