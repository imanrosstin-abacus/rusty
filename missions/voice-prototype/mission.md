# Voice prototype on the Mac

**Goal:** you can call Rusty on the Mac, ask it something out loud, and hear an answer that uses its real sensors.

**Based on:** [plan, phase 2](../../plan/plan.md#phase-2-talk), [design](../../design/phase-2-talk.md)

## Description

The voice part of phase 2, running on the Mac with its own microphone and speakers. The Pi waits for its power supply, and this does not need it. It replaces the design's estimates with measurements, before we fit it into the Pi.

The voice program runs next to [rusty-pi](../../engineering/dev/rusti-pi/README.md) and asks it for `/surroundings`. With the ESP32 plugged into the Mac, the answers use the real sensors.

**Not included**
- Running on the Pi. How fast Piper speaks there stays the least certain step of phase 2, and it can only be measured on the Pi.
- Moving. Rusty answers "I can't drive yet".
- The wake word "Hey Rusty", which must be trained. The prototype listens for "Hey Jarvis", which exists already. See the open questions.
- The display, and speaking when something happens.

## Needed before we start

- The Mac: Intel, macOS 15, 32 GB of memory, with a built-in microphone and speakers. Checked on 2026-12-25.
- **Python 3.12 on the Mac.** It has only 3.9, which is too old for the speech packages. Task 02 downloads a ready-made one into the voice folder, next to the existing one. Homebrew would have to compile it, because it hardly supports Intel Macs any more.
- A free Groq account and an API key: task 01.
- The ESP32 with its sensors, for the real answers. The simulated one works too.

## Task queue

Tasks run one at a time, from top to bottom. This table is the only place that holds a task's status. See the [rules](../README.md#running-the-queue).

| Task | Who | Status |
| --- | --- | --- |
| [01 Create the Groq key](tasks/01-groq-key.md) | user | done |
| [02 Let Rusty speak](tasks/02-speak.md) | agent | in progress |
| [03 Understand speech](tasks/03-understand.md) | agent | todo |
| [04 Answer with the sensors](tasks/04-answer.md) | agent | todo |
| [05 Listen for the wake word](tasks/05-wake-word.md) | agent | todo |
| [06 Hold a conversation](tasks/06-conversation.md) | agent | todo |
| [07 Measure it](tasks/07-measure.md) | user | todo |

## Mission test

Run this when every task is done.

**Done when:** Rusty answers when called, holds a conversation of several turns, and uses no tokens while idle.

1. Say "Hey Jarvis, is it dark in here?" with the lights on, then off: the answer is right both times.
2. Ask how warm it is, then "and was it warmer half an hour ago?": the second answer understands the first question.
3. Say "move forward": Rusty says that it can't drive yet.
4. Turn off Wi-Fi and ask something: Rusty says that it has no internet, and does not crash.
5. Leave it idle for an hour with normal talking in the room: no requests to Groq, except after a false wake-up, which the log shows.

## Open questions

1. **"Hey Rusty":** training it needs a graphics card or a rented computer such as Google Colab, because this Mac has neither a suitable one nor an Apple chip. Do it after the prototype works?
