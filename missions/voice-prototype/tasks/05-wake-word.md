# 05 Listen for the wake word

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Rusty listens all the time, but nothing leaves the Mac before it hears "Hey Jarvis". openWakeWord does this on the Mac itself.

## Steps

1. Detect "Hey Jarvis" with the ready-made model. Its license allows only non-commercial use, which fits this project.
2. Play a short sound when it is heard, so that the user knows Rusty is listening.
3. Log every detection with its score, to choose the threshold.

## Done when

- [x] The wake word is heard, and nothing else reaches Groq

## Test

1. Run the tests: all pass, with recorded or generated samples.
2. The user says it 10 times from 1 metre: at least 9 are heard.
3. Ten minutes of normal talking: no detection.

## Diary

**2026-12-25**
- The code is written. Test 1: pass on the Mac, including Rusty's own voice saying "Hey Jarvis" to the real model.
- Scores from 0.2 are logged as "almost". The threshold is 0.5.
- First "Hey Jarvis" of the user: heard, score 0.89.
- Second "Hey Jarvis": heard, score 0.60, closer to the threshold of 0.5.
- Third: heard, score 0.61. Almost heard 54 seconds before, with 0.47. If that was the user, 0.5 is too strict. Tests 2 and 3 decide it.
- The user confirms that the 0.47 was a missed "Hey Jarvis". The threshold is now 0.4, and scores from 0.1 are logged. Tests 2 and 3 must show whether that is right.
- Test 2, asked for 10 tries, nobody counted them: 12 heard, with scores of 0.41 to 1.00, and at most 2 missed (0.23 and 0.25). Four of the 12 were under 0.5. The user: "LGTM honestly". So 12 of 12 to 12 of 14, which can be just under the 9 in 10 of the test. Task 07 repeats it with a count.
- Test 3, 11 minutes of carrying on as normal: no false wake-up, highest score 0.24. We don't know how much was said in that time.
- The threshold stays at 0.4.
