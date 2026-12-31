# 14 Keep the conversations

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Asked for by the user on 2026-12-28: "I want to log rusty's convo." Phase 6 plans a log for each person. This one comes first, and doesn't know who speaks.

## Steps

1. Save what people say and what Rusty answers, as text with times, where a new version doesn't delete it.
2. A command to read and to delete it.
3. Rusty says that it keeps the words when someone asks.
4. Every conversation is a session with a number, and one can be deleted alone.

## Done when

- [ ] A conversation with Rusty can be read afterwards, and is still there after an update

## Test

1. Talk with Rusty, then run `engineering/deploy/conversations.sh`: every sentence is there, with its time.
2. Install a new version: the conversation is still there.
3. Ask Rusty whether it records you: the answer is true.
4. Delete one of two sessions: only that one is gone.

## Diary

**2026-12-28**
- We read "log the convo" as the text, not the sound. The user was told so.
- One file a day in the data volume of the voice, readable only for its owner. No page shows them, because anyone on the Wi-Fi could open it.
- A failed write, such as on a full SD card, never stops Rusty from talking.
- Not decided: whether old days are deleted by themselves. For now nothing is.
- **The model denied it:** asked "Do you record what I say?", it said twice that it keeps nothing, although its instructions said the opposite. So now it only picks the question out, and the answer is a fixed sentence of ours.
- Installed at 12:58, without a voltage drop. Two test lines were written, read and deleted again. The folder is readable only for its owner. Real sentences of Rusty are kept too. Left: read a real conversation, and see that it survives the next update.
- "Forget what I said." got "Sure thing.", although nothing is deleted. The fixed sentence now covers that too. It comes with the next update.
- The user asked how to delete a single conversation, and then: "Let's track each session. Once we added the camera, we can try to associate a session with a person". Sessions are built now, and the link to a person is in the [design of phase 6](../../../design/phase-6-remember-people.md#sessions).
- Sessions installed at 13:20, without a voltage drop. **Tests 2 and 4 pass:** the line from before the update was still there, and two test sessions were listed, read and deleted one by one while it stayed. They used numbers 1 and 2. Left: a real conversation.
- **2026-12-30:** the user puts up a sign, "You are being recorded by a robot", and wants no more announcements about logging and privacy from Rusty. In our code Rusty only spoke about it when the model took a question for one about recording: twice in all, both on 2026-12-29. The questions that lead to it are fewer now, and the answer is short: "Yes! I write down our words, but I never keep the sound." Older talks and "forget" have sentences of their own.
- Installed 2026-12-30 at 20:24, voice version 20261230-202247.
