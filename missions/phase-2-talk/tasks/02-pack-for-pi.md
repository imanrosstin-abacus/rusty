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

- [x] The voice container runs on the Pi next to rusty-pi, and waits for a microphone

## Test

1. Deploy it: both containers are healthy, and rusty-pi keeps its data.
2. Stop the voice container: `/health` of rusty-pi still answers.

## Diary

**2026-12-27**
- Built on the Mac for the Pi in 2 minutes 14 seconds, 138 MB. Docker's memory limits don't work on this Pi, because its kernel starts with `cgroup_disable=memory`, so the voice container is the first to end when memory runs out.
- First version: the program did not find the microphone, because Docker hides `/proc/asound` from containers. It now reads `/sys/class/sound`.
- The user connected a fifine USB microphone, whose own headphone jack plays the sound. **The voltage dropped for 6 seconds when it was plugged in** (10:38:05), with its large light on. With the light off, the power held for 90 seconds of work on 2 cores while it recorded and played. So plug things in while the Pi is off.
- A new device can start silent: the fifine was at 0 %. The program sets the volume to 40 % and stops the fifine from playing its own microphone.
- Test 1: pass. Both containers are healthy. Waiting for "Hey Rusty" takes 50 % of one core and 193 MB, at 58 °C. More than 410 MB of memory stay free.
- Test 2 is not run yet: stopping the voice container while rusty-pi answers.
