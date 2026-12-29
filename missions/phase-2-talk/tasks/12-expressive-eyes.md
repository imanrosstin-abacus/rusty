# 12 Give the eyes expressions

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Asked for by the user on 2026-12-27: more art in the eyes, with eyebrows, hearts and stars as pupils, and an own look for being picked up and for being interrupted. Green eyes replace the green background of [task 09](09-show-awake.md). All pictures are drawn in advance.

The list of expressions is in the [README of rusty-pi](../../../engineering/dev/rusti-pi/README.md#the-eyes).

## Steps

1. Draw the expressions, and let the user choose.
2. Save them as pictures that the Pi only has to show.
3. The voice program and the sensors choose the expression.
4. Install both on the Pi.

## Done when

- [ ] The user likes the eyes on Rusty, and can see at once whether a conversation is on

## Test

1. Hold a conversation: the eyes are green from the wake word on, look up while Rusty thinks, and are white after the goodbye.
2. Interrupt Rusty, praise it, thank it, and pick it up: each time the eyes fit.
3. The answers start as fast as before, and the voltage doesn't drop.

## Diary

**2026-12-27**
- The user first asked for fewer details, and then chose the detailed one ("I like the left one (animated) if we can afford it"). Both cost the Pi the same.
- "Let's make the grok eyes a bit more noticeable": the whole eye is green now, with a glow, not only the iris.
- Not GIF: it has only 256 colors, and the Pi would need another program to read it. The pictures are packed as the display wants them.
- Measured on the Pi: sending a picture takes 80 ms, however little of it changed. 15 pictures a second are safe, 25 are too many. Unpacking one takes 1.5 ms.
- Steps 1 to 3 are done, and all tests pass.
- **Step 4 is done, at 21:50, without a voltage drop:** rusty-pi in 42 s, voice in 59 s, both with only code. All eight expressions of a conversation were shown on the display and moved. rusty-pi uses 3.6 % of one core while Rusty listens or thinks (before: 8.1 % for thinking), and 1.5 % at rest. The whole Pi works 5 to 14 % of a core more while the eyes move.
- Next: the user holds a conversation and picks Rusty up.
