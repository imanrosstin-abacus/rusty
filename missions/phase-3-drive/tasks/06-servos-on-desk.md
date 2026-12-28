# 06 Test the servos on the desk

**Mission:** [Phase 3: Drive](../mission.md)

## Description

Before anything is printed around them: do both servos spin without end, in both directions? A 180° version can be sent by mistake.

## Steps

1. Connect one servo at a time, without a wheel, as the guide says. It gets its 5 V from the servo regulator or another 5 V supply, **never from the Pi**.
2. The agent sends slow, fast, forward, back and stop.
3. Find the signal at which each servo stands still, and note it.
4. Measure body, screw holes and horn for the printed parts.

## Done when

- [ ] Both servos spin both ways and stand still at their own neutral signal

## Test

1. One minute in each direction: no stop at 180°.
2. Pull the USB cable while it spins: it stops.
3. Close the control page while it spins: it stops.

## Diary

Nothing yet.
