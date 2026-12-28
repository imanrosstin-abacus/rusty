# 01 Let the ESP32 turn the servos

**Mission:** [Phase 3: Drive](../mission.md)

## Description

The firmware gets commands from the Pi over the same USB cable that carries the readings, and turns the two servos. It is the last line of defence, so it stops by itself when it hears nothing.

## Steps

1. Add a line that the Pi sends: speed of the left and of the right servo, from -100 to 100.
2. Turn it into servo signals on pins 25 and 26. Accept nothing outside the limits.
3. Stop both servos 200 ms after the last valid command, after a start, and after a broken line.
4. Report what the servos do, so that rusty-pi and the tests can see it. The sensors must keep working as before.

## Done when

- [ ] The ESP32 follows commands, and stops by itself without them

## Test

1. With the ESP32 on the Mac and no servos: send commands for a minute. The reports follow them.
2. Stop sending: the report says `stopped` within 200 ms, plus the time of one line.
3. Send broken lines and too large numbers: nothing turns.
4. All sensor readings keep arriving.

## Diary

**2026-12-27**
- The user said yes to the start.
- Steps 1 to 4 are written, as firmware 0.4.0. It compiles without warnings and uses 24 % of the program memory. The test of the command line passes.
- A timer of the chip stops the wheels, not the main program, so that they stop even if the program hangs.
- Next: the tests, on the user's spare ESP32 at the Mac. The one on Rusty stays where it is.
