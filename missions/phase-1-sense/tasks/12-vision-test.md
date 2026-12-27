# 12 Test vision on the Pi

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Find out whether the Pi 3B can find a person in a picture, fast enough and with the memory it has. It uses saved photos, so it needs no camera. The result decides what we buy for [phase 5](../../../design/phase-5-be-aware.md#what-the-vision-test-decides).

It is in this mission because it needs only a healthy Pi, not because sensing depends on it.

## Steps

1. The user takes 30 photos with the phone, 15 to 20 cm above the floor, with the widest lens:
   - 20 with one person at 1, 2 and 3 m: from the front, side and back, standing and sitting, 5 of them in weak light
   - 10 without a person: chairs, a coat on a hook, a TV that is on
2. Keep the photos on the Mac and the Pi only, and never in git. Delete them from the Pi afterwards.
3. Pick two or three small models that run with NCNN on a 64-bit Pi: the newest YOLO nano, and one or two lighter ones such as NanoDet or YOLOX nano. Note their licences.
4. Run each one on the Pi at 320 and 640 pixels, in a container of its own. Note the time per image from file to answer, the persons found, and the false ones.
5. Repeat the best one for 10 minutes while rusty-pi, the wake word and the rest of the voice program are loaded too. Note the free memory, swap, temperature and `vcgencmd get_throttled`.
6. Piper is there anyway, so time a 10-word sentence. That is [test 1 of phase 2](../../../design/phase-2-talk.md#tests).
7. Find the result in the [table of the design](../../../design/phase-5-be-aware.md#what-the-vision-test-decides), and make the changes it lists. The user decides about anything that costs money.

## Done when

- [ ] The numbers are in the diary, and the design has measurements instead of estimates
- [ ] The plan, design and wishlist follow the row of the table that applies

## Test

The Pi 3B passes if one model does all of this in step 5:

1. **Speed:** at most 1.3 seconds per image, for 9 out of 10 images.
2. **Finding:** a person in at least 18 of the 20 photos, and in at most 1 of the 10 without one.
3. **Memory:** at least 100 MB stays available, and nothing is stopped for lack of memory.
4. **Power and heat:** `get_throttled` stays `0x0`.

A model that fails is a result too: the task is done when the table was applied.

## Diary

**2026-12-25**
- Asked for by the user, who wondered whether the Pi can run YOLO.
- What others measured: a Pi 3 B+, a little faster than ours, needs 0.43 seconds per image with [SSD MobileNet v1](https://arxiv.org/html/2409.16808v1). A Pi 4 does [3 images a second with YOLOv8 nano at 640 pixels](https://github.com/Qengineering/YoloV8-ncnn-Raspberry-Pi-4), and a Pi 5 does 20. No number found for a YOLO nano on a Pi 3. Our guess is 1 to 3 images a second at 320 pixels.
- The limit of 1.3 seconds comes from "come closer" in under 20 seconds, see `design/calculations.py`. The 100 MB is our own choice.
