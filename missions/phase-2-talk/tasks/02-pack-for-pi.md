# 02 Pack the voice program for the Pi

**Mission:** [Phase 2: Talk](../mission.md)

## Description

The voice program becomes its own container next to rusty-pi, so that a problem with one does not stop the other.

## Steps

1. Write a Dockerfile and a service, built on the Mac like rusty-pi, with the sound library it needs.
2. Give it access to the sound devices, and to the Groq key as a read-only file outside the project.
3. Extend `engineering/deploy/deploy.sh`, with the rollback it already has.
4. Without a microphone it waits and says so in the log, instead of restarting again and again.

## Done when

- [ ] The voice container runs on the Pi next to rusty-pi, and waits for a microphone

## Test

1. Deploy it: both containers are healthy, and rusty-pi keeps its data.
2. Stop the voice container: `/health` of rusty-pi still answers.

## Diary

Nothing yet.
