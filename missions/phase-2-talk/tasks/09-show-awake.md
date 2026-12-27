# 09 Show on the display when Rusty is awake

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Asked for by the user on 2026-12-27: the background changes color while Rusty is awake and sends sound to Groq. Only the background, so that it doesn't get in the way of what else the display shows.

- **Dark blue:** Rusty waits for "Hey Rusty". No sound leaves the Pi.
- **Green:** from the wake word until the conversation ends.

The voice program tells rusty-pi, and rusty-pi draws. If the voice program dies, the background goes back after 10 seconds.

## Steps

1. The agent writes both parts, and tests them without the display.
2. The user connects the [display](../../../design/wiring/display.md).
3. The agent changes the settings on the Pi, installs both programs and restarts it.

## Done when

- [x] The background is green during a conversation, and dark blue at all other times

## Test

1. Hold one conversation: the background turns green within a second after the wake word, and dark blue after the low tone.
2. Stop the voice program during a conversation: the background is dark blue within 11 seconds.
3. The answers start as fast as before, and the power flags stay at `0x0`.

## Diary

**2026-12-27**
- Step 1 is done, with a file in place of the display. Not installed on the Pi yet: that would restart the voice program while the user counts mistaken wake-ups.
- The user has 7 female to female wires, so the light gets its 3.3 V from the breadboard.
- The user asked whether a voltage drop at the start should block this. It should not: the drops were short, without file errors, and the Pi runs cleanly after the start.
- **Connected, and it works.** The user saw the eyes, and green during a test signal ("It's green now. Wow."). In a real conversation of 7 answers, rusty-pi drew green from the wake word to the goodbye, 52 s. The answers started as fast as before, after 1.2 s on average.
- The voltage dropped once, for 4 s, 16 s after power-on. Not since. So the last part of test 3 fails until the PiShop supply is here.
- Asked whether the screen stayed green during the conversation and dark blue afterwards, the user said: "Yes! looks good!"
- Test 2 passed only in the cloud, with both real programs and a file as the display: dark blue 10 s after the voice program was killed.
