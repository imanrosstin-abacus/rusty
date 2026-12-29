# 16 Tell stories, and sound friendly

**Mission:** [Phase 2: Talk](../mission.md)

## Description

The user, 2026-12-29: "It talks like it wants to pickup a fight with me", "The tune of the sentences are a bit neutral to say the least". Rusty also refused to tell a story.

## Steps

1. Tell the language model that it can tell stories, jokes and riddles, and to be warm: humor instead of denial, and an offer with every no.
2. Tell Groq's voice how to speak. It takes a [direction in square brackets](https://console.groq.com/docs/text-to-speech/orpheus).
3. Once the user likes the tone, make all fixed sentences again with it.

## Done when

- [ ] The user finds Rusty friendly

## Test

1. `python -m tests.live_check`: stories, jokes, remarks and unhappy people, next to everything from before.
2. The user talks to Rusty and asks for a story.

## Diary

**2026-12-29**
- Not a limit: all 28 requests to Groq worked. The model refused by itself, a minute after it had told a story, and then repeated its refusal. Our prompt never mentioned stories.
- Of the model's 9 answers that evening, 7 were curt: refusals without an offer, one flat denial, bare values.
- Compared four directions, two sentences each, by pitch. "Cheerful" was as flat as no direction. "Playful" moves most, and is higher: about 280 to 300 Hz instead of 200 to 215. No direction was spoken aloud. One recording each, so small differences may be chance. We start with "playful".
- The other fixed sentences keep the old, flat sound for now, because the free plan allows 100 sounds a day.
