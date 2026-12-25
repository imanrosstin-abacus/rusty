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

- [ ] The latest value and its time are known for every sensor
- [ ] A missing ESP32 or a broken line does not stop the server
- [ ] The tests run with one documented command

## Test

1. Run the tests: all pass.
2. Run rusty-pi directly on the Mac, with the real ESP32 plugged in: the log shows readings arriving. Unplug it and plug it back in: they resume without a restart.
3. Run `engineering/deploy/deploy.sh --local`: it succeeds without an ESP32.

## Diary

Nothing yet.
