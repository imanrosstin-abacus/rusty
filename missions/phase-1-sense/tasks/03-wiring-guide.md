# 03 Write the wiring guide

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Turn the pin table of the [design](../../../design/phase-1-sense.md#wiring-one-esp32-also-used-in-phases-3-and-4) into a guide that can be followed with the parts from task 01. It covers only the six sensors of this phase.

## Steps

1. Write `design/wiring/phase-1-sense.md`: a table of every wire, from sensor pin to ESP32 pin, using the pin labels from the log of task 01.
2. State the supply of each sensor. Everything that feeds an ESP32 pin must stay at or below 3.3 V. Check the data sheets for this, above all the SR501, which needs a 5 V supply.
3. Add a check for shorts between power and ground before the first power-on.
4. Link the guide from the design doc.

## Done when

- [ ] Every sensor pin has a destination, and no ESP32 pin is used twice
- [ ] The pins match the design doc
- [ ] No ESP32 input can receive more than 3.3 V

## Test

1. Compare the guide with the pin table in the design doc: the pins for all six sensors are the same.
2. The user reads the guide and has no open questions.

## Log

Nothing yet.
