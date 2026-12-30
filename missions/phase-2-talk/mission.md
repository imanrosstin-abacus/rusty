# Phase 2: Talk

**Goal:** you can call Rusty itself, not the Mac, and hold a conversation with it.

**Based on:** [plan, phase 2](../../plan/plan.md#phase-2-talk), [design](../../design/phase-2-talk.md)

## Description

The [voice prototype](../voice-prototype/mission.md) works on the Mac. This mission moves it into Rusty. Tests on the Pi showed on 2026-12-27 that it hears the wake word and interruptions in time when Groq makes the voice. See the [results](../../engineering/qa/pi-voice-speed/README.md).

Tasks 01 to 05 need no new parts, so they come before the microphone and the speaker.

**Not included**
- Moving. Rusty answers "I can't drive yet" until phase 3.
- The 4-microphone array. Task 07 shows whether we need it.

## Needed before we start

- The voice prototype. Done, except for its mission test.
- Before task 06: the USB microphone and the USB speaker, [here](../../logistics/inventory.md) since 2026-12-29.
- For answers with real sensors: the ESP32 connected to the Pi, [phase 1, task 10](../phase-1-sense/tasks/10-connect-to-pi.md). Without it, Rusty says that it doesn't know.
- The fan is not needed for this: the highest temperature with this way of talking was 59 °C.

## Task queue

Tasks run one at a time, from top to bottom. This table is the only place that holds a task's status. See the [rules](../README.md#running-the-queue).

| Task | Who | Status |
| --- | --- | --- |
| [01 Make listening lighter](tasks/01-lighter-listening.md) | agent | done |
| [02 Pack the voice program for the Pi](tasks/02-pack-for-pi.md) | agent | done |
| [03 Put the Groq key on the Pi](tasks/03-key-on-pi.md) | agent | done |
| [04 Keep fixed sentences as sound](tasks/04-fixed-sentences.md) | agent | done |
| [05 Hold a conversation with recorded questions](tasks/05-recorded-questions.md) | agent | done |
| [06 Connect the microphone and the speaker](tasks/06-connect-sound.md) | user | in progress |
| [07 Measure it in the room](tasks/07-measure.md) | user | todo |
| [08 Start by itself](tasks/08-starts-by-itself.md) | agent | in progress |
| [09 Show on the display when Rusty is awake](tasks/09-show-awake.md) | user | done |
| [10 Give Rusty a living face](tasks/10-living-face.md) | agent | done |
| [11 Speak first when something happens](tasks/11-speak-first.md) | agent | done |
| [12 Give the eyes expressions](tasks/12-expressive-eyes.md) | agent | in progress |
| [13 Switch the screen off at night](tasks/13-screen-off.md) | agent, wire by the user | in progress |
| [14 Keep the conversations](tasks/14-conversation-log.md) | agent | in progress |
| [15 Count and limit what Groq costs](tasks/15-groq-budget.md) | agent | in progress |
| [16 Tell stories, and sound friendly](tasks/16-friendlier.md) | agent | in progress |
| [17 Redesign the eyes, minimalistic](tasks/17-minimalistic-eyes.md) | agent | todo, **optional** |

**Task 17 is optional.** Start it only when the user says so. The mission can be done without it.

## Mission test

Run this on Rusty when every task is done.

**Done when:** Rusty answers when called, holds a conversation of several turns, and uses no tokens while idle.

1. Say "Hey Rusty, is it dark in here?" from 1.5 metres: the answer is right, and starts within 3 seconds.
2. Ask a second question that only makes sense after the first: Rusty understands it.
3. Interrupt a long answer with "wait wait wait": Rusty stops and listens.
4. Turn off the internet and ask something: Rusty says that it has none.
5. Leave it idle for a day: no requests to Groq, except after a false wake-up, which the log shows.

## Open questions

1. **Free plan of Groq:** its voice allows 100 requests a day, and 3,600 tokens. That is roughly 50 to 100 answers. If that is too few, a paid plan costs about $0.003 an answer. **Decided on 2026-12-29:** the user switched to the paid plan, with a limit of $5 a month at Groq and an email at $3. Our own limit is $10 a day, set by the user on the same day.
