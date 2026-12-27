# 01 Check the parts

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Find out what we really have before anything is wired or bought. The inventory does not list what is in the two ESP32 starter kits, and some sensors come in versions with different pins.

## Steps

1. Open both ESP32 kits and list the contents. Look for a breadboard, jumper wires, resistors and a USB cable that carries data.
2. Find these sensors from the 22-piece kit, using the [pictures](#pictures) below: BMP280, DHT11, LM393 light sensor, SR501, TTP223B, tilt switch. Note the labels printed next to their pins, or take a photo.
3. Check that the light sensor has an analog output, often marked `AO`. If it has only `DO`, find the KY-018 as a replacement.
4. Check whether the BMP280 has its pins soldered on.
5. Tell the agent, who updates the [inventory](../../../logistics/inventory.md) and, if something is missing, the [wishlist](../../../logistics/wishlist.md).

## Pictures

Cropped from the user's [photos](../../../logistics/raw/photos/overview.jpg) of our own parts. The TTP223B touch sensor is missing: it is lost.

### Used in phase 1, or considered for it

| Sensor | Picture | How to recognize it |
| --- | --- | --- |
| BMP280 | ![BMP280](../../../logistics/raw/sensors/bmp280.jpg) | Tiny purple board. The pins are not soldered. Not used. |
| DHT11 | ![DHT11](../../../logistics/raw/sensors/dht11.jpg) | Blue box with a grid of holes, on a small black board. |
| LM393 light sensor | ![LM393 light sensor](../../../logistics/raw/sensors/lm393-light.jpg) | Blue board with a round light sensor at the end. 3 pins, no `AO`. Not used. |
| KY-018, the replacement | ![KY-018, the replacement](../../../logistics/raw/sensors/ky-018-light.jpg) | Black board with a small round light sensor at the end, and 3 pins. |
| SR501 | ![SR501](../../../logistics/raw/sensors/sr501.jpg) | White dome on a green board. The picture shows the back. The [pin labels](../../../logistics/raw/photos/sr501.jpg) are under the dome. |
| Tilt switch | ![Tilt switch](../../../logistics/raw/sensors/tilt-switch.jpg) | Like the LM393 light sensor, but with a brass tube at the end. |

### The rest of the kit, not needed now

| | | |
| --- | --- | --- |
| Soil moisture<br>![Soil moisture](../../../logistics/raw/sensors/soil-moisture.jpg) | KY-008 laser<br>![KY-008 laser](../../../logistics/raw/sensors/ky-008-laser.jpg) | Water level<br>![Water level](../../../logistics/raw/sensors/water-level.jpg) |
| Voltage<br>![Voltage](../../../logistics/raw/sensors/voltage.jpg) | Speed<br>![Speed](../../../logistics/raw/sensors/speed.jpg) | KY-024 Hall<br>![KY-024 Hall](../../../logistics/raw/sensors/ky-024-hall.jpg) |
| DuPont cable<br>![DuPont cable](../../../logistics/raw/sensors/dupont-cable.jpg) | HC-SR04 ultrasonic<br>![HC-SR04 ultrasonic](../../../logistics/raw/sensors/hc-sr04.jpg) | SW-420 vibration<br>![SW-420 vibration](../../../logistics/raw/sensors/sw-420-vibration.jpg) |
| TCRT5000 tracking<br>![TCRT5000 tracking](../../../logistics/raw/sensors/tcrt5000-tracking.jpg) | KY-037 microphone<br>![KY-037 microphone](../../../logistics/raw/sensors/ky-037-microphone.jpg) | Obstacle avoidance<br>![Obstacle avoidance](../../../logistics/raw/sensors/obstacle-avoidance.jpg) |
| Raindrop<br>![Raindrop](../../../logistics/raw/sensors/raindrop.jpg) | KY-022 infrared<br>![KY-022 infrared](../../../logistics/raw/sensors/ky-022-infrared.jpg) | KY-003 Hall<br>![KY-003 Hall](../../../logistics/raw/sensors/ky-003-hall.jpg) |

## Done when

- [x] The contents of the kits are in the inventory
- [x] The pin labels are in the diary below
- [x] Missing parts are on the wishlist, or there are none

## Test

1. Compare the parts on the table with the updated inventory: every sensor, a breadboard, enough wires and a USB data cable are there.

## Diary

**2026-12-24: the user sent photos** ([overview](../../../logistics/raw/photos/overview.jpg), [sensors 1](../../../logistics/raw/photos/sensors-1.jpg), [2](../../../logistics/raw/photos/sensors-2.jpg), [3](../../../logistics/raw/photos/sensors-3.jpg), [ESP32](../../../logistics/raw/photos/esp32.jpg), [LM393](../../../logistics/raw/photos/lm393-light.jpg)). Pins are listed in the order printed on the board.

| Sensor | Labels on our part | Use it? |
| --- | --- | --- |
| BMP280 | `VCC` `GND` `SCL` `SDA` `CSB` `SDO`. The pins are not soldered | **No.** Left out by the user |
| DHT11 | `+` `out` `-`. Came with a 3-wire cable | Yes, now also for temperature |
| LM393 light sensor | `DO` `GND` `VCC`. No `AO` | No, it only says on or off |
| KY-018 | `S`, unlabeled middle pin, `-` | Yes, instead of the LM393 |
| SR501 | 3 pins, labels not visible. They may be under the dome | No. The user found no labels, so it is left out |
| TTP223B | Lost | No |
| Tilt switch | `DO` `GND` `VCC` | Yes |

| Other parts | Found |
| --- | --- |
| ESP32 boards | 2, model ESP-32U, pins soldered and labeled. They came without accessories |
| Breadboards | 3, with 30 rows each |
| Jumper wires | A colored bundle and a few loose ones. The visible ends are male, the other ends are outside the photo |
| Resistors | None |
| USB cable | 1, micro USB to USB-A. Not known yet whether it carries data |

**Decision by the user:** leave out the BMP280. Rusty therefore does not know the air pressure, and temperature comes from the less accurate DHT11.

**Closed on 2026-12-24.** The user confirmed that the TTP223B is lost and asked to go on. It is not on the wishlist: phase 1 works without it. What was still open moved to the tasks that need it:
- Does the USB cable carry data? Task 02.
- The pin labels of the SR501, and what is at the other ends of the jumper wires: task 03.

**2026-12-25: the SR501 is back in phase 1.** The user found its pin labels and sent a [photo](../../../logistics/raw/photos/sr501.jpg) without the dome. From left to right, with the pins at the top: `VCC` `OUT` `GND`. This corrects the table above, and the user asked to add it again.

**2026-12-26: the TTP223B is found.** The user sent a [photo](../../../logistics/raw/photos/touch.jpg). With the pins at the top, from left to right: `SIG` `VCC` `GND`. It is in the inventory, but not back in phase 1.

Sources: [SR501](https://components101.com/sensors/hc-sr501-pir-sensor), [LM393 light sensor with 3 or 4 pins](https://kunkune.co.uk/shop/arduino-sensors/lm393-optical-sensitive-resistance-light-detection-photosensitive-sensor-4-pin-3-pin/).
