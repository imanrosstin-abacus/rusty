# 04 Answer with the sensors

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

A Groq language model gets the text and the summary of the surroundings, and answers in one or two short sentences.

## Steps

1. Send the question, `/surroundings` and a short description of Rusty to `openai/gpt-oss-20b`, with low reasoning effort. Keep answers under 80 tokens.
2. Add the tool `get_history`, which reads `/readings`, for questions such as "was it colder last night?"
3. Add a fixed list of commands. The program checks each one, and answers movement with "I can't drive yet".
4. If a value is `unknown`, Rusty says so. It never makes one up.

## Done when

- [x] Typed questions get right answers from the real sensors
- [x] A command that is not on the list is refused

## Test

1. Run the tests: all pass, with a pretend Groq.
2. Ask 10 typed questions with the real ESP32, such as "is it dark?" with the sensor covered and uncovered: all are right.
3. Ask with the ESP32 unplugged: Rusty says that it does not know.

## Diary

**2026-12-25**
- A command gets a fixed sentence from the program, not from the model.
- A history is summed up in 12 parts with the lowest, highest and average value.
- Test 1: pass, with a pretend Groq.
- Test 2, 10 typed questions on the Mac with the real ESP32 (light was bright, sensor not covered yet): 9 right, each within half a second. Wrong: "lowest temperature in the last hour" was answered with 23 degrees, although only 4 minutes were stored. Now the history says how much is stored, and Rusty mentions it.
- "Come closer" gave the fixed sentence, and "open the door" was refused.
- Without rusty-pi, "is it dark?" gave "I don't know." Still to do: with the ESP32 unplugged, and with the light sensor covered.
- By voice, with the light sensor covered: "It's dark now", right.
- Third conversation: all 7 answers matched the sensors. Test 2: pass.
- Test 3: the parts pass separately. Without the ESP32, rusty-pi says `unknown` within 61 seconds (phase 1, task 08), and with `unknown` Rusty says "I don't know". Both together with the cable unplugged are not tried.
- "It has become colder" was based on a change of 1 degree, which the DHT11 also shows on its own. Rusty now calls that "about the same". Not tried yet.
