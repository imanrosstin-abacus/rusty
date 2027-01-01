# Phase 8: Better harness

**Goal:** Rusty gets more out of its language model, because the software around the model is better.

**Based on:** [plan, phase 8](../../plan/plan.md#phase-8-better-harness). The design doc comes from task 01.

## Description

Asked for by the user on 2026-12-31. The **harness** is the software around the language model. Today it is mostly in [`brain.py`](../../engineering/dev/voice/rusty_voice/brain.py):

| Part | Today |
| --- | --- |
| Instructions | One fixed text for every question |
| What is sent along | The sensor values, and the last 10 questions of this conversation with their answers |
| Tools | Earlier sensor values, movement commands, and fixed answers about what Rusty keeps |
| Model | GPT-OSS 20B at Groq. A second model answers when the first reaches its limit |
| Checks | A [list of test questions](../../engineering/dev/voice/tests/live_check.py), run by hand after a change of the instructions |

**Not included**
- Recognizing people, their profiles, whose conversation it was, and "forget me". That is [phase 6](../../design/phase-6-remember-people.md).
- The wiring inside Rusty.

## Decided

- **2026-12-31, the SR501 is only a hint.** The user wants this motion sensor to tell the harness that people may be around, and not to activate anything, because it isn't accurate enough. It misses people who sit still, Rusty's own driving triggers it, and it has given [false signals](../phase-2-talk/tasks/13-screen-off.md#diary). Today the model already gets the seconds since the last movement with every question.
  **One exception, decided the same day:** movement still opens Rusty's eyes in the dark, and keeps them and the screen on. It only takes Rusty from asleep to awake: when the eyes already show something, such as a conversation, movement must not change them. The code already works like this, checked the same day. See `dark_and_quiet` in [`surroundings.py`](../../engineering/dev/rusti-pi/app/surroundings.py) and `Feelings` in [`display.py`](../../engineering/dev/rusti-pi/app/display.py).

## Needed before we start

- The conversations of [phase 2](../phase-2-talk/mission.md), which already work. Nothing to buy for task 01.

## Task queue

Tasks run one at a time, from top to bottom. This table is the only place that holds a task's status. See the [rules](../README.md#running-the-queue). Task 01 proposes the others.

| Task | Who | Status |
| --- | --- | --- |
| [01 Review the harness and propose what to improve](tasks/01-review-harness.md) | agent, choices by the user | todo |

## Mission test

**Done when:** to be decided in task 01.

## Open questions

1. **What should get better first?** For example memory, new abilities, or more natural answers.
2. **Who builds the memory of earlier conversations?** Phase 6 wants Rusty to "pick up the conversation", but doesn't say how the model gets the old words. Proposal: phase 6 decides whose conversation it was and what may be kept, and this phase gives it to the model.
3. **When?** This phase needs only phase 2, so it can come before phases 4 to 7.
4. **What happens to the other things that use the SR501?** They stay as they are until the user decides otherwise.
   - Rusty mentions a sudden drop in temperature, except when it is dark and nothing has moved for 5 minutes.
   - [Phase 6](../../design/phase-6-remember-people.md#animals-optional) plans to take a picture and look for an animal when the sensor fires (optional).
   - [`greet_on_motion.py`](../../engineering/dev/esp32/greet_on_motion.py) says a greeting on the Mac. It runs only when someone starts it.
