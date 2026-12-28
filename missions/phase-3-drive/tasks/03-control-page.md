# 03 Build the control page

**Mission:** [Phase 3: Drive](../mission.md)

## Description

A page at `/drive` for the phone and the Mac.

## Steps

1. Buttons for forward, back, left and right, and a large stop button. On the Mac, the arrow keys too.
2. Hold to drive, release to stop. The page also stops when it is hidden, when a call comes in, or when the finger slides off.
3. Show whether Rusty listens to the page, and why if it does not.

## Done when

- [x] A simulated Rusty can be driven from the phone and from the Mac

## Test

1. In a browser with the simulated ESP32: every button gives the right speeds, and each way of letting go stops.
2. The user tries it on the phone, with the simulated Rusty on the Mac.

## Diary

**2026-12-27**
- The page is built: four large buttons, a red stop button, and Rusty's eyes, which look where it drives. The background is dark blue while Rusty stands and green while it moves, like the display.
- "Moving" is what the ESP32 reports, not what the page asked for.
- The page remembers the PIN on that phone or computer.
- **Test 1: pass.** 29 checks in a browser as an iPhone and as a Mac, with the simulated ESP32: all buttons, two at once, arrow keys, and every way of letting go, such as a finger that slides off, another window in front, a closed page and the stop button of someone else.
- Next: the user tries it on the phone.
- The user got a link to a pretend Rusty on the Mac, and answered with a thumbs up and a rocket. No details on how it feels yet.
- The user asked to go on with task 04, so this one is done. The feeling of the buttons counts again on the floor, in task 12.
