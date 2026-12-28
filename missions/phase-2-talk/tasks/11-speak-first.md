# 11 Speak first when something happens

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Rusty notices since [phase 1, task 09](../../phase-1-sense/tasks/09-detect-events.md) when it is picked up and when the temperature drops fast, but its sentence only went to the log. Now Rusty says it.

- At most one sentence every 10 minutes, as before.
- Never during a conversation. What happened more than 10 seconds ago is forgotten.
- Nothing about the temperature while Rusty's eyes are closed, so that it wakes nobody at night.
- "Wait wait wait" or "Hey Rusty" stops the sentence, and then Rusty listens.
- No request to Groq: the sentences are kept as sound.

## Steps

1. rusty-pi tells what happened, at `/event`. The sentences move to the voice program.
2. The voice program asks rusty-pi all the time, and speaks when nobody is talking with Rusty.
3. Make the sound of the 5 sentences once on the Mac, in Rusty's voice.
4. Install both on the Pi, [at half speed](../../../engineering/deploy/deploy.md#while-the-power-supply-is-weak) or on the PiShop supply.

## Done when

- [x] Rusty says something when the user picks it up

## Test

1. Tip Rusty: within 2 seconds it says one of three sentences.
2. Do it again at once: it stays silent.
3. Tip it during a conversation, 10 minutes later: it does not interrupt.

## Diary

**2026-12-27**
- The user asked where this was. It was planned for phase 2, but had no task.
- A real case from the log of that day: at 19:13 the temperature fell from 22 to 19 °C within a minute, and the humidity from 36 to 29 %, and both recovered slowly. That looks like cold air from outside, not like a wrong reading. "Did someone open a window?" was chosen about 2 minutes after it began.
- Steps 1 and 2 are written. All tests pass. The two programs also ran together on the agent's computer, with the simulated ESP32 and a pretend microphone and loudspeaker: when it was "tipped", the voice program said "Hey, where are we going?".
- Step 3 is done, with 5 requests to Groq. The files begin with 0.3 to 0.9 s of silence, and one is quieter than the others. The voice program now cuts the silence and makes quiet ones louder, for all fixed sentences.
- The user asked for gentler updates, because of the weak power supply. `deploy.sh` now sends only our own code, unless the packages have changed, and slows the Pi down by itself. See [deploy.md](../../../engineering/deploy/deploy.md). Tried on the agent's computer with a pretend Pi: the first deployment, an update with only code (6 seconds), and going back from a broken version.
- **Installed on Rusty in the evening, without a voltage drop.** With the packages, which were needed once: rusty-pi 99 s, voice 251 s and 186 MB. An update of rusty-pi with only code then took 45 s and 0.2 MB, instead of about 58 MB. Before, Docker's sign-in helper on the Mac hung for minutes and had to be tried again.
- The work at idle is as before: rusty-pi 1.5 % of one core, voice 50 %.
- The new version set the EarPods to 40 %, which is much quieter than the 61 % they had. The code now keeps 61 % for them; it goes on Rusty with the next update.
- **Tests 1 and 2: pass, by the user and the log.** At 21:04:41 rusty-pi noticed it, and the sentence began 0.16 s later. A second signal right after it stayed silent. Test 3, during a conversation, was not done on Rusty.
