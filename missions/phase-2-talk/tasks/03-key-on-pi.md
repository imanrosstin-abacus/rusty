# 03 Put the Groq key on the Pi

**Mission:** [Phase 2: Talk](../mission.md)

## Description

The voice program on the Pi needs the key. It never goes through the chat, the project or the image, and it is easy to replace. The user asked the agent to do it, on 2026-12-27.

## Steps

1. Write [set-groq-key.sh](../../../engineering/deploy/set-groq-key.sh), which copies or replaces the key without showing it, and checks it with Groq.
2. Write [check-secrets.sh](../../../engineering/qa/check-secrets.sh), which finds keys in the files, the history and every new commit.
3. Describe both in the [deployment guide](../../../engineering/deploy/deploy.md#the-groq-key).

## Done when

- [x] The Pi has the key in a file that only its owner can read
- [x] No key is in git, and a commit with a key is refused

## Test

1. `engineering/deploy/set-groq-key.sh`: Groq accepts the key from the Pi.
2. `ls -l ~/.config/rusty/env` on the Pi: only the owner can read it.
3. `engineering/qa/check-secrets.sh`: no keys. A test commit with an invented key is refused.

## Diary

**2026-12-27**
- The user asked the agent to bring the key to the Pi, to keep it out of GitHub, and to make it easy to replace.
- Tests 1 to 3: pass. Groq accepts the key from the Pi, only `iman` can read the file, and there is no key in the files or in the history. Every commit on the Mac is checked now.
- A review found that the first version of the check missed a key in a very large commit and in binary files, and that a wrong new key replaced the old one before Groq had checked it. Both are fixed and tested with invented keys.
- The key was never opened or shown.
