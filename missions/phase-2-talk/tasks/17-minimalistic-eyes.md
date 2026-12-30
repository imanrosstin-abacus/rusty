# 17 Redesign the eyes, minimalistic (optional)

**Mission:** [Phase 2: Talk](../mission.md)

**Do not start before the user says so.**

## Description

Asked for by the user on 2026-12-30: the eyes on the display should get the minimalistic look of the eyes on the 3D models, with [horns](../../../design/mechanical/bodies/horned/horned.png) or [without](../../../design/mechanical/bodies/hornless/hornless.png). Both models have the same eyes. They would replace the detailed ones from [task 12](12-expressive-eyes.md).

What makes the look, from `eyes.part.txt` in both models:
- One flat amber shape for each eye, `#ffb52e`, on black. No white of the eye, no shading, no colored ring
- The upper edge is a straight cut, lower towards the nose. It does the work of the lid and the eyebrow
- A round black pupil with one small dot of light

## Steps

1. Draw a few versions of the usual eyes, and let the user choose one before the rest is drawn.
2. Draw every [expression](../../../engineering/dev/rusti-pi/README.md#the-eyes) in that look, in `eyes/draw.py`. Their names stay, so that nothing else has to change.
3. Show the user all of them moving, and install them on Rusty after a yes.

**This must stay:**
- Only the expressions of a conversation are green, so that everyone can see when sound leaves Rusty.
- The lightning bolts for a low battery, which the user likes. They get the new look too.

## Done when

- [ ] The user likes the new eyes on Rusty's display

## Test

1. The automatic tests pass, so every expression is there and repeats without a jump.
2. From 2 metres away, the user can tell apart: usual, listening, thinking, sleeping and low battery.
3. The eyes on the display match those on the printed body's model.

## Diary

Nothing yet.
