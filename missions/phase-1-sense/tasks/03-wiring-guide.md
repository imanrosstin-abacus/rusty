# 03 Write the wiring guide

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Turn the pin table of the [design](../../../design/phase-1-sense.md#wiring-one-esp32-also-used-in-phases-3-and-4) into a guide that can be followed with the parts from task 01. It covers only the four sensors of this phase: DHT11, KY-018, tilt switch and SR501.

## Steps

1. Ask the user what the other ends of the jumper wires are, and how many there are.
2. Write `design/wiring/phase-1-sense.md`: a table of every wire, from sensor pin to ESP32 pin, using the pin labels from the diary of task 01.
3. State the supply of each sensor. Everything that feeds an ESP32 pin must stay at or below 3.3 V. Check the data sheets for this, above all the SR501, which needs a 5 V supply.
4. Add a check for shorts between power and ground before the first power-on.
5. Draw a schematic and a layout diagram, as the user asked.
6. Link the guide from the design doc.

## Done when

- [x] Every sensor pin has a destination, and no ESP32 pin is used twice
- [x] The pins match the design doc
- [x] No ESP32 input can receive more than 3.3 V

## Test

1. Compare the guide with the pin table in the design doc: the pins for all four sensors are the same.
2. The user reads the guide and has no open questions.

## Diary

**2026-12-24**
- The [guide](../../../design/wiring/phase-1-sense.md) has a schematic, a layout and a table of 14 wires.
- The user has 20 wires, found no labels on the SR501 and left it out, and has taken the cable off the DHT11.
- Test 1: pass. The pins of all three sensors match the design doc.
- Test 2: pass. The user answered the open points of the first version and asked only for diagrams, which are now in the guide.

**2026-12-25: SR501 added**, as the user asked after finding its labels.
- Wires 15 to 19 are new. Wires 1 to 14 did not change, so anything already connected can stay. This uses 19 of our 20 wires.
- The SR501 needs 4.5 V or more, so the `5V` pin is now used, in a breadboard row of its own. The data sheet gives 3.3 V for its signal, so it goes straight to pin 35.
- Test 1, repeated: pass. The pins of all four sensors match the design doc.
- Test 2, for the new part: open until the user has read it.
