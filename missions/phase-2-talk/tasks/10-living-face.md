# 10 Give Rusty a living face

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Asked for by the user on 2026-12-27. The eyes were only a placeholder. Now they show what Rusty does:

- **They blink** every 3 to 7 seconds.
- **They look up and around while Rusty thinks**, from the end of a question until the first sound of the answer.
- **They close when it is dark and nothing has moved for 5 minutes.** They open when something moves, when it gets bright, or when someone calls Rusty.

The background still shows whether Rusty is awake, and nothing else.

## Steps

1. The voice program also tells rusty-pi when it thinks.
2. rusty-pi moves the eyes, and draws only when something changes.
3. Install both on the Pi, without restarting it.

## Done when

- [ ] The user sees Rusty blink, look around while it thinks, and close its eyes in the dark

## Test

1. Ask Rusty something: the eyes move until the answer starts.
2. Darken the room and leave it for 6 minutes: the eyes are closed. Walk in: they open within a few seconds.
3. Drawing takes at most 10 % of one core, and the answers start as fast as before.

## Diary

**2026-12-27**
- No new phase for this: it is a small part of talking, needs no parts, and uses what the display already does.
- Steps 1 and 2 are done. The light sensor isn't [calibrated](../../phase-1-sense/tasks/11-calibrate.md) yet, so Rusty may think that a dim room is dark.
