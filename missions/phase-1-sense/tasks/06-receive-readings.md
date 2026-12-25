# 06 Receive the readings in rusty-pi

**Mission:** [Phase 1: Sense](../mission.md)

## Description

rusty-pi reads the JSON lines and keeps the latest value of each sensor in memory. A simulated ESP32 makes it possible to develop and test everything up to task 09 on the Mac, where Docker can't reach the USB port.

## Steps

1. Add a reader for the serial port that runs in the background and reconnects by itself. Without an ESP32, the server must still start and `/health` must still answer.
2. Add a simulated ESP32 that sends the same lines, switched on by a setting. It is off by default, so that Rusty never reports invented readings.
3. Give each reading the time it arrived. Skip broken lines and log them.
4. Set up pytest for rusty-pi, with tests for good, broken and missing lines. Add the test command to [qa.md](../../../engineering/qa/qa.md).

## Done when

- [x] The latest value and its time are known for every sensor
- [x] A missing ESP32 or a broken line does not stop the server
- [x] The tests run with one documented command

## Test

1. Run the tests: all pass.
2. Run rusty-pi directly on the Mac, with the real ESP32 plugged in: the log shows readings arriving. Unplug it and plug it back in: they resume without a restart.
3. Run `engineering/deploy/deploy.sh --local`: it succeeds without an ESP32.

## Diary

**2026-12-25**
- `/health` now also says whether the ESP32 is connected. The status stays `ok` without one, or a loose cable would make a deployment roll back.
- Broken lines are logged at most 5 times a minute. After opening the port, the Mac can replay a lot of old text.
- A line can arrive in two parts, so the reader joins them.
- The code also runs on Python 3.9, because the Mac has that version. The container has 3.12.
- Test 1: pass. 43 tests, on Python 3.9 and 3.13.
- Test 2, with the real ESP32 on the Mac: all five sensors arrive, and opening the port does not restart the ESP32. The Mac repeated the same half line 22,526 times right after opening; the server skipped them, and the log stayed short.
- Test 3: pass. `deploy.sh --local` succeeds without an ESP32, and `/health` says `not set up`.
- Test 2, unplugged for 15 seconds: pass. `/health` said `disconnected`, then `connected`, and the readings resumed without a restart. So all three tests pass.
