# 16 Tell stories, and sound friendly

**Mission:** [Phase 2: Talk](../mission.md)

## Description

The user, 2026-12-29: "It talks like it wants to pickup a fight with me", "The tune of the sentences are a bit neutral to say the least". Rusty also refused to tell a story.

## Steps

1. Tell the language model that it can tell stories, jokes and riddles, and to be warm: humor instead of denial, and an offer with every no.
2. Tell Groq's voice how to speak. It takes a [direction in square brackets](https://console.groq.com/docs/text-to-speech/orpheus).
3. Once the user likes the tone, make all fixed sentences again with it.

## Done when

- [x] The user finds Rusty friendly

## Test

1. `python -m tests.live_check`: stories, jokes, remarks and unhappy people, next to everything from before.
2. The user talks to Rusty and asks for a story.

## Diary

**2026-12-29**
- Not a limit: all 28 requests to Groq worked. The model refused by itself, a minute after it had told a story, and then repeated its refusal. Our prompt never mentioned stories.
- Of the model's 9 answers that evening, 7 were curt: refusals without an offer, one flat denial, bare values.
- Compared four directions, two sentences each, by pitch. "Cheerful" was as flat as no direction. "Playful" moves most, and is higher: about 280 to 300 Hz instead of 200 to 215. No direction was spoken aloud. One recording each, so small differences may be chance. We start with "playful".
- The other fixed sentences keep the old, flat sound for now, because the free plan allows 100 sounds a day.
- "Still sounds low!" (the user, 19:02). By ear it had been louder at a true 75 %, so the speaker had probably fallen back to 40 %. In addition, Groq's voice is quiet by itself and differs from one sentence to the next: about 0.1 of full scale, with single peaks near the top. The user heard that too: "Sounds like recorded quietly!" Every sentence is now raised to 0.22, about 5 dB in the median, and a limiter holds down the peaks.
- The voice program crashed at 18:57:50, because the speaker had lost its USB connection for a moment at 18:49. Now it opens the speaker again and repeats the sentence.
- The volume went back to 40 % after such a fault. It is a setting now, `engineering/deploy/volume.sh`, and is applied at the start of each conversation.
- The agent's live checks used about 80 of the 100 free requests of the day, so Rusty could hardly answer in the evening. Now a second model with its own limit takes over. The live check must stay small on days when the user talks to Rusty.
- "Tell my son a bedtime story" made the model stop the wheels ("I'm standing still"), whatever the prompt said. Now a request for a story is sent without the tools.
- Installed at 19:10. In 9 conversations until 20:45: no crash, volume at 75 % each time, first sound after 1 s in the median. The second model took over 3 times. **But Groq's free limit for speech ran out 6 times** from 19:44 on, and Rusty said that it can't say its answer. Stories need much speech, and the free plan has only 100 requests and 3,600 tokens a day.
- "Hey Rusty" scored 0.41 to 0.92 with the new microphone, sometimes only just enough. To be watched.
- The user switched Groq to the paid plan, with a limit of $5 a month and an email at $3. Its limits, read from the answers: 100,000 requests or more a day for each model. Rusty gets its own sentence for the monthly limit; before, it would have said "Let's talk again tomorrow".
- The user at 21:13: "The playful sound is so much better! thanks!" So the older fixed sentences are recorded again in this tone.
- 21 fixed sentences recorded again with "playful" and installed at 21:15. Every word is understood. Five stayed flat, so they get livelier words, with an exclamation mark. They go in with the next version.
- To check: at 21:12:28 a story was stopped by "wait wait wait" with a score of only 0.27. If nobody said it, Rusty's own louder voice did.
