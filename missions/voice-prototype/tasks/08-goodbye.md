# 08 End a talk by voice

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

The user can end a conversation by saying so, instead of waiting for 8 seconds of silence. Rusty confirms that it heard it.

## Steps

1. When the whole sentence is a goodbye, such as "goodbye", "stop listening" or "that was all", end the conversation at once.
2. Rusty says "Okay, bye!", then the low tone sounds. The silent ending keeps only the tone.
3. Do not send the goodbye to the language model.

## Done when

- [x] Rusty says goodbye and stops listening, and a sentence that only contains such words does not end the talk

## Test

1. Run the tests: all pass.
2. The user ends a talk with "goodbye", and another with "that was all": Rusty says "Okay, bye!" both times, and the log shows no more requests.
3. Say "stop listening to the radio": the talk goes on.

## Diary

**2026-12-25**
- Asked for by the user. No second wake word is needed: during a talk, the sentence is already turned into text, so the program compares the text.
- It does not work while Rusty speaks, because it doesn't listen then. Its answers are short.
- "Stop" alone stays a movement command.
- The code is written. Test 1: pass.
- Test 2 and 3, by the user on the Mac: pass. Two talks ended with "Goodbye" and "That was all", Rusty said "Okay, bye!" both times, and nothing was sent afterwards. "Stop listening to the radio" did not end the talk.
- That sentence did call the command `stop`, so Rusty said "I'm already standing still". "How are you doing?" only got "Hello!", and the weather was answered with the room's temperature. The prompt is changed for all three.
- With the changed prompt, all three questions get good answers from the real model (4 of 4 in `live_check`).
- The user's first "That was all" was not picked up, probably because Rusty was speaking or thinking then. Proposed: "Hey Rusty" interrupts Rusty while it speaks. The user agreed, and wants "wait wait wait" as well: task 10.
