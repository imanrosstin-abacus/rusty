# 06 Hold a conversation

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Join the parts: idle, wake word, listening, thinking, speaking, and listening again.

## Steps

1. After an answer, listen again without the wake word. Go back to idle after 8 seconds of silence.
2. Do not listen while speaking, because the microphone would hear Rusty.
3. Remember the conversation until it ends. Do not store it.
4. Limits: 20 turns or 5 minutes a conversation, and US$1 a day. Count the use in a file, so that a restart does not reset it.

## Done when

- [x] Several turns work without repeating the wake word
- [x] Every limit ends the conversation with a sentence

## Test

1. Run the tests: all pass, including every limit.
2. The user has a conversation of 5 turns with real sensors.
3. Stay silent for 8 seconds: Rusty is idle, and the log shows no more requests.

## Diary

**2026-12-25**
- The code is written. Test 1: pass, including every limit.
- A question in the same breath as "Hey Jarvis" works too. The wake word is cut from the text.
- Any error ends the conversation with a sentence.
- First conversation of the user, 5 turns with the real sensors: test 2 passes. "Sounds snappy!" From the end of the recording to the first sound: 0.5 to 0.9 seconds, after the 0.6 seconds of silence that end a sentence.
- Silence ended it, and nothing was sent afterwards: test 3 passes.
- "How about now? Is it dark in here?" got "It's still bright", because the light was measured only every 10 seconds. Firmware 0.3.0 reports a big change within half a second.
- A greeting got a list of sensor values, and "Rusty" was written as "Rosty". Both are changed, and not tried yet.
- Second conversation, 4 turns. With firmware 0.3.0, "dark" was known 3 seconds before the question was understood. Two answers were poor: "And now?" got all sensor values, and "Is the light back on?" got "I can't see the light". The prompt is changed, and `tests/live_check.py` asks the real model such questions after every change.
- "How about now?" got the older answer again in the check. Now each question keeps the senses of its time, and 15 of 15 answers were right.
- Third conversation: 7 turns, all right, no errors. "Sounds snappy and perfect!" The limits are only tested automatically.
