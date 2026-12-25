# 07 Measure it

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Replace the estimates in the [design](../../../design/phase-2-talk.md) with measurements. The user speaks, and the agent reads the log.

## Steps

1. Delay: 10 questions, from the end of speaking to the first word of the answer, split into its steps.
2. Distance: say the wake word 10 times each at 1, 1.5 and 3 metres, in quiet and with music. The Mac has a different microphone than Rusty, so this is only an indication.
3. False wake-ups: leave it on for a day of normal household noise.
4. Cost: compare the log with the usage page of Groq.
5. The agent writes the results into the design.

## Done when

- [ ] Delay, distance, false wake-ups and cost are in the design

## Test

1. Compare with the specs: an answer starts within 3 seconds, 9 out of 10 wake words are heard at 1.5 metres, and there is fewer than 1 false wake-up a day.

## Diary

**2026-12-25**
- Delay, from the log of 16 questions in three conversations: 1.3 seconds on average, at most 1.6, including the 0.6 seconds of silence. Well under 3 seconds.
- Cost, from our own count: 7 questions and answers cost US$0.0019. The comparison with Groq's usage page is still to do.
- Still to do with the user: distance, and a day of household noise. Both wait, because the user wants to go on, and "Hey Rusty" (task 09) needs them again anyway.
