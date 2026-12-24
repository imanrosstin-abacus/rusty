# 02 Set up the ESP32 firmware project

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Create the program for the ESP32, and prove that we can build it, flash it and hear from it. No sensors yet. It uses PlatformIO with the Arduino framework, so that both the user and agents can build it with one command.

## Steps

1. Create the project in `engineering/dev/esp32/`, with fixed versions of the platform and libraries.
2. Send one JSON line at start with the firmware version, and a heartbeat line every 10 seconds, at 115200 baud.
3. Describe the line format in `engineering/dev/esp32/README.md`: sensor name, value, unit, and how a failed reading looks. Task 06 relies on it.
4. Document how to build, flash and watch the output. The user connects the ESP32 to the Mac over USB.

## Done when

- [ ] The firmware builds and flashes from the Mac with documented commands
- [ ] The line format is documented

## Test

1. Flash the ESP32 and watch the serial output for a minute: one start line, then a heartbeat every 10 seconds, all valid JSON.
2. Press the reset button: the start line appears again.

## Log

Nothing yet.
