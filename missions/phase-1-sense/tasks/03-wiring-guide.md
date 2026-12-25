# 03 Write the wiring guide

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Turn the pin table of the [design](../../../design/phase-1-sense.md#wiring-one-esp32-also-used-in-phases-3-and-4) into a guide that can be followed with the parts from task 01. It covers only the three sensors of this phase: DHT11, KY-018 and tilt switch.

## Steps

1. Ask the user what the other ends of the jumper wires are, and how many there are.
2. Write `design/wiring/phase-1-sense.md`: a table of every wire, from sensor pin to ESP32 pin, using the pin labels from the diary of task 01.
3. State the supply of each sensor. Everything that feeds an ESP32 pin must stay at or below 3.3 V. Check the data sheets for this.
4. Add a check for shorts between power and ground before the first power-on.
5. Draw a schematic and a layout diagram, as the user asked.
6. Link the guide from the design doc.

## Done when

- [x] Every sensor pin has a destination, and no ESP32 pin is used twice
- [x] The pins match the design doc
- [x] No ESP32 input can receive more than 3.3 V

## Test

1. Compare the guide with the pin table in the design doc: the pins for all three sensors are the same.
2. The user reads the guide and has no open questions.

## Diary

**2026-12-24**
- The [guide](../../../design/wiring/phase-1-sense.md) has a schematic, a layout and a table of 14 wires.
- The user has 20 wires, found no labels on the SR501 and left it out, and has taken the cable off the DHT11.
- Test 1: pass. The pins of all three sensors match the design doc.
- Test 2: pass. The user answered the open points of the first version and asked only for diagrams, which are now in the guide.
