# 09 Train "Hey Rusty"

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Replace the borrowed "Hey Jarvis" with Rusty's own name.

## Steps

1. The user runs [wake_word.ipynb](../../../engineering/dev/voice/training/wake_word.ipynb) on Google Colab. The free version has the graphics card it needs.
2. The agent puts the model into the voice folder, and compares its scores on the Mac with those on Colab.
3. The agent chooses the threshold from the tests below.

## Done when

- [x] "Hey Rusty" starts a conversation, about as reliably as "Hey Jarvis" did

## Test

1. The voices in `hey_rusty.zip` get about the same scores on the Mac as on Colab.
2. The user says it 10 times from 1 metre: at least 9 are heard.
3. Ten minutes of normal talking, with words such as "rusty" and "trust me": no detection.

## Diary

**2026-12-25**
- Asked for by the user.
- Chosen: the training script of openWakeWord, because our program and the Pi can run its models. The original notebook no longer runs on today's Colab. A public domain version from August 2026 does, and ours is based on it. Its author reports 1.5 to 2 hours on the free graphics card, and that free sessions can be cut off.
- Not chosen: LiveKit's trainer. Its own comparison says that it hears better, but it needs another account and another program to run the model. It is the next thing to try if ours is too weak.
- The notebook ran here from start to end in a tiny version, without a graphics card and with made-up background data. It has not run on Colab yet.
- Trained on Colab in 1 hour and 45 minutes. Of 200 new voices it hears 98.5%, and 0.5% of 200 sentences that sound alike, at every limit from 0.3 to 0.5.
- Test 1: pass. On the Mac the scores of 60 voices differ by at most 0.0005.
- Rusty can wake itself: "I'm Rusty" in its own voice scores up to 0.94, and a higher limit does not solve that. So the wake word does not count while Rusty says a text with its name. "Wait wait wait" will.
- Test 2, by the user: 9 of 10 heard. Pass. In 4.5 minutes the log shows 18 heard, with 0.41 to 0.92, and 11 almost heard, up to 0.36. Several people tried, so the log does not say who was missed.
- **It misses high voices, among them the user's 7-year-old son.** The training voices are all adults. A silent test agrees: raised by 5 semitones, 27 of 30 voices are heard, by 7 semitones 17, and by 9 only 9. A lower limit hardly helps.
- So it is trained again, with 40% of all voices raised by 2.5 to 10 semitones, in pitch and in the size of the throat. Sentences that sound alike are raised too, or it would learn that every high voice counts. No child is recorded for this. "Wait wait wait" gets the same.
- Test 3, ten minutes of normal talking, waits for the new model.
- Trained again with raised voices. Of the raised test voices it now hears 85% instead of 62%, of the normal ones 95% instead of 96%, and still about 1% of the sentences that sound alike. On the Mac, voices raised by 9 semitones: 26 of 30 instead of 9. A real child has not tried it yet.
- "I'm Rusty" in its own voice still wakes it about as often, so the rule for its name stays.

**2026-12-26**
- The user and their son tried the second model: it hears the son better, but misses the user much more often. In 3.5 minutes 9 were heard and 5 almost, up to 0.34. The silent checks did not show this: computer voices are only a rough guide.
- So both models listen now, and either one is enough. The first is `hey_rusty.onnx` again, the second `hey_rusty_high.onnx`. With 120 test voices, 53 of 60 are heard, and 1 of 60 sentences that sound alike, the same one as with each model alone. The log shows the score of each model.
- Test 3, the ten minutes of normal talking, is still open, and matters more with two models.
- The user and their son tried both models together: "works good enough". Done.
- Test 3 was not run: nobody talked normally for ten minutes with these models. The day-long test in task 07 covers it, so false wake-ups are not known yet.
- The log of that last test: 6 heard in 2 minutes, all by both models, with 0.79 to 0.94, and one almost heard (0.00 and 0.23). It does not show who spoke, or that two models hear more than one.
