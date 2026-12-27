# 10 Interrupt Rusty

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

"Wait wait wait" or the wake word stops Rusty while it speaks. It then listens, and the conversation goes on.

## Steps

1. While Rusty speaks, listen on the Mac only for these two. Nothing is sent, and everything else is ignored, because the microphone also hears Rusty.
2. When one is heard, stop the sound, play the high tone, and listen.
3. Train "wait wait wait" with [wake_word.ipynb](../../../engineering/dev/voice/training/wake_word.ipynb), after "Hey Rusty".

## Done when

- [x] "Wait wait wait" stops a long answer, and the next sentence is understood

## Test

1. Run the tests: all pass.
2. Rusty says a long text at normal volume, 5 times without anyone speaking: it never interrupts itself.
3. The user interrupts it 10 times: at least 8 work.

## Diary

**2026-12-25**
- Asked for by the user, after a "That was all" got lost while Rusty spoke.
- Chosen: a model of its own. Sending the sound to Groq while Rusty speaks would cost requests for Rusty's own voice.
- The code is written, and works with the wake word already. Test 1: pass. How well a word is heard over Rusty's own voice is not known yet.
- "Wait wait" counts as well, but a single "wait" does not: it is too short to recognize well, and part of many normal sentences.
- Test with "Hey Jarvis" over a fixed story (`rusty_voice.interrupt`): the user stopped it in 5 of 5 rounds, with 0.86, 0.99, 0.88, 0.40 and 0.50. Round 4 took 34 seconds, so earlier tries may have been missed there. Without anyone speaking, 2 of 2 stories played to the end, highest score 0.00. Test 2 asks for 5.
- The user heard knocking in the first two stories, when the Mac listened and spoke at once. It is gone with a larger sound buffer. That added a second of silence after each sentence, so all sentences now share one stream.
- While Rusty speaks, 0.25 is now enough instead of 0.4: words are harder to hear over its voice, and its own voice scored 0.00.
- The first training of "Wait wait wait" was lost. Google ended the free session after about 3 hours, half an hour before the end, because the free graphics card time was used up. "Hey Rusty" had been trained twice in the same session. Next time: this word alone, and download the voices or features as soon as they are made.

**2026-12-26**
- Test 3 with "Hey Rusty": 3 of 4 stories stopped, after 24, 19 and 7 seconds, with 0.85, 0.67 and 0.45. The user says that at least half of the tries were missed. Rusty's voice was "crystal clear", so the knocking is gone. Not good enough: Rusty's own voice covers the word, and a lower limit would not help.
- New: `rusty_voice/echo.py` removes Rusty's own voice from the microphone. We know the sound that is played, so an adaptive filter learns how it arrives, and subtracts it. It works on sound and not on words, so it does not matter whether the microphone would understand Rusty's words differently.
- Simulated with 40 generated "Hey Rusty" over speech in an echoing room, with an unknown delay: 40 of 40 are heard when both are equally loud, instead of 13. When Rusty is 5 dB louder, 39 of 40. Nobody speaking: no false alarm. Rusty gets 19 dB quieter, for 2 % of one processor core. The ready-made filter of WebRTC heard only 11 of 40 in a similar simulation.
- A real loudspeaker distorts more than a simulated one, so the user's test decides.
- The same test with the filter, at 44 to 57 % volume instead of 26 %: 4 of 4 stories stopped, after 7, 12, 11.5 and 22 seconds, with 0.72, 0.45, 0.32 and 0.75. The user: "it picked up all of my commands", and "it only failed when my son was 4 meters away". Nobody speaking: played to the end, highest score 0.00.
- In the real room, Rusty gets 10 dB quieter in the first story, learning included, instead of the simulated 19. The limit of 0.25 is needed: 0.32 would have been missed at 0.4.
- Open: "Wait wait wait". A child at 4 meters is not heard over Rusty's voice. That is worth testing again with the microphone Rusty will use, since the Mac's own is made for someone sitting in front of it.
- Google refused the free graphics card again at 15:32. Without one, its free computer makes 0.8 voices per second, about 38 hours for all 110,000. Kaggle is the free alternative, and the notebook now saves its result there too. Not tried yet.
- On Kaggle, a new account must wait a few hours before it can run anything. The first run made all 110,000 voices, and then Kaggle canceled it after 1 hour 57 minutes ("Canceled by backend", exit code 137), without a reason. Nothing of a canceled run is kept. So `training/kaggle.py` now makes two runs of it: the first only makes the voices and saves them, the second trains.

**2026-12-27**
- "Wait wait wait" is trained, on Google Colab: Google gave its free graphics card again at 22:09 on 2026-12-26, and it took 2 hours 6 minutes. Of 200 generated voices each: 76 % heard at 0.4, 3 % false alarms with similar phrases. At 0.25, the limit while Rusty speaks: 84 % of the adult voices and 77 % of the raised ones. That is weaker than "Hey Rusty" (96 %). The user's test decides.
- Rusty's own voice sets it off only with "wait wait" (0.87), and once in 8 with "Please wait, I am thinking" (0.38). So "wait wait wait" does not count while Rusty says a text with the word "wait". "Hey Rusty" still does. The story of the test scores 0.00.
- The user's test with "Wait wait wait", at 45 % volume: stories 3, 4 and 5 stopped after 10, 6 and 7 seconds, with 0.35, 0.83 and 0.31. The "Hey Rusty" models stayed at 0.00. Story 1 played with the sound at 0 %, so it says nothing. Story 2 played to the end with 0.00; whether the user spoke there is not known, and neither is the number of tries.
- **The user: "wait wait wait is good enough."** So the task is done, without the 10 counted tries of test 3. Two of the three stops were close to the limit of 0.25. "Hey Rusty" keeps working as the surer way to interrupt.
- Not measured in this test: whether the next sentence is understood. Rusty listens in the same way as after an interruption with "Hey Rusty". The mission test covers it.
