# 17 Redesign the eyes, minimalistic (optional)

**Mission:** [Phase 2: Talk](../mission.md)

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

- [x] The user likes the new eyes on Rusty's display

## Test

1. The automatic tests pass, so every expression is there and repeats without a jump.
2. From 2 metres away, the user can tell apart: usual, listening, thinking, sleeping and low battery.
3. The eyes on the display match those on the printed body's model.

## Diary

**2026-12-30**
- The user gave the go, and asked for a set for all current eyes at once. So step 1 is skipped: no versions to choose from first.
- All 15 expressions are drawn in `eyes/minimal.py`, with the measures of the 3D model. Rusty still uses `eyes/draw.py`.
- Hearts, stars and bolts are cut out of the eye like the pupil. The snow, the small heart and the sparkles are gone. One "z" stays, so that sleeping doesn't look like a switched-off screen.
- Every expression repeats without a jump (checked by a script).
- Next: the user looks at the preview. After a yes, `minimal.py` takes the place of `draw.py`, and goes on Rusty.
- **The user chose them as they are:** "I liked the minimalistic eyes! let's keep them!" So they are in `eyes/draw.py` now, and `minimal.py` is gone.
- Test 1 passes. The pictures are the same as in the preview, and take 1.1 MB instead of 2.8.
- **Back to the detailed eyes:** `git checkout 6605eb3 -- engineering/dev/rusti-pi/eyes/draw.py`, then install as usual.
- Left: install them when Rusty is on, then tests 2 and 3 on the display.
- **Installed 2026-12-30 at 20:25**, version 20261230-202458, without a voltage drop. Usual, listening, thinking and sleeping were sent to the display. Left: the user says how they look there.

**2026-12-31**
- The user, asked how the eyes look on the display: "Looks good!" Done. Test 2 was not run one by one, and low battery was not shown there: that comes with [task 14 of phase 3](../../phase-3-drive/tasks/14-battery-modes-on-rusty.md).
