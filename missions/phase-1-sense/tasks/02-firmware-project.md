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

- [x] The firmware builds and flashes from the Mac with documented commands
- [x] The line format is documented

## Test

1. Flash the ESP32 and watch the serial output for a minute: one start line, then a heartbeat every 10 seconds, all valid JSON.
2. Press the reset button: the start line appears again.

## Diary

**2026-12-24**
- The firmware project is in `engineering/dev/esp32/`, with PlatformIO 6.1.18 and platform espressif32 6.10.0. It builds without errors and uses 20% of the flash.
- **Blocked:** no ESP32 is connected to the Mac, so flashing and both tests are not done. The Mac has only USB-C ports and our cable is USB-A, so the user needs an adapter. This also shows whether the cable carries data.
- **First try to connect, still blocked:** the user plugged in the ESP32. The Mac sees a USB hub with a card reader, but no ESP32 behind it, so nothing was flashed. Likely causes: a cable that only charges, or a loose plug.
- **Second try: done.** The ESP32 appears as `/dev/cu.usbserial-0001` (CP2102 chip), through the USB hub. The cable carries data.
  - Flashing: pass.
  - Test 1: pass. One start line, then six heartbeats in a minute, 10 seconds apart, all valid JSON. Only the boot loader's own text before the start line is not JSON, as documented.
  - Test 2: pass. The start line appears again after a reset. The reset came from the Mac over USB, which uses the same reset pin as the button.
- Added later, as the user asked: `engineering/deploy/deploy-esp32.sh` builds, flashes and checks in one command.
- **Spare ESP32 tested: pass.** The user asked for this, because both the board and the cable were replaced after the first try, so we didn't know which one had failed.
  - Setup: the spare, with the user's white USB cable, through the USB hub, and nothing on its pins.
  - It still had its factory firmware, which shows that it is not the board we flashed before.
  - `deploy-esp32.sh`: pass, firmware 0.1.0. Then one start line and six heartbeats in a minute, 10 seconds apart.
  - So the board was not at fault. The likely cause of the first failure is the first cable, or a loose plug. The first cable was not tested again.
  - Not tested: the sensor pins of the spare.
