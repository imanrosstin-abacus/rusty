# 08 Start by itself

**Mission:** [Phase 2: Talk](../mission.md)

## Description

After a restart of the Pi, Rusty listens again without anyone doing anything.

## Steps

1. Start the voice program with the Pi, and again when the microphone is unplugged and plugged in.
2. Show in `/health` of the voice program whether it hears, speaks and reaches Groq.

## Done when

- [x] After a restart, "Hey Rusty" works without any other step

## Test

1. The user restarts the Pi: within 2 minutes Rusty answers.
2. Unplug and plug in the microphone: it answers again within a minute.

## Diary

**2026-12-27**
- Test 1 passes: after two starts of the Pi, everything came back without help. The voice program was ready about 1 minute 40 seconds after power-on, and the user talked with it.
- Test 2 waits: plugging in the microphone while the Pi runs lets the voltage drop on the Amazon supply.
- Step 2 is open. The voice program has no `/health`, only a sign of life that Docker checks.
