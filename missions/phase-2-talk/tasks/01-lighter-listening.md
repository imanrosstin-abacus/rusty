# 01 Make listening lighter

**Mission:** [Phase 2: Talk](../mission.md)

## Description

While Rusty speaks, listening takes about 89 % of one core on the Pi. It keeps up, but playing the sound and receiving it from Groq come on top. This makes room for them.

## Steps

1. Measure on the Pi which parts take the time: the echo filter, the search for the delay, the shared part of the word models, and each word.
2. Speed up the slowest ones. First ideas: the echo filter with smaller numbers (`complex64`), and one shared model for waiting and interrupting.
3. Run `speed-test.sh speaking` before and after.

## Done when

- [x] Listening while speaking takes at most 65 % of one core on the Pi

## Test

1. `engineering/qa/pi-voice-speed/speed-test.sh speaking`: at most 65 % of one core, all 8 interruptions heard, none without a reason.
2. The voice tests pass, and the echo is removed as well as before.

## Diary

**2026-12-27**
- The user asked to proceed with the development. The software tasks start before they have looked at the whole queue, because they are easy to change.
- **Word models: about 40 % less work in the cloud, with exactly the same scores.** openWakeWord keeps 10 seconds of sound, and copied all of it for every frame. It now keeps 0.16 seconds, which is all it uses.
- **Its reset took over a second on the Pi, by estimate**: it computes 4 seconds of noise again. Rusty resets before every answer, so every answer would have started later. The result is now kept, and a reset takes 0.1 ms instead of 85 ms in the cloud.
- Waiting and interrupting now share one model, which saves about 30 MB.
- **Echo filter: half the work**, with 32-bit numbers and by cutting off the too long parts of the filter in turns. In the same simulation as before, it hears the same: 39 of 40 when equally loud, 37 of 40 when Rusty is 5 dB louder, and no false alarm. The echo gets 17.5 dB quieter, as before.
- **On the Pi: 63 to 64 % of one core, instead of 89 %.** All 8 interruptions heard, none without a reason, and at most 0.26 s late instead of 0.74 s. At most 60.7 °C, no new voltage drop. Both tests pass.
- The filter now ignores a delay that it finds only once, because in a real conversation with headphones it took noise for an echo. The test ran with this change; Rusty itself gets it with the next installation.
