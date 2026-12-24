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

Cropped from the seller's [photo of the kit](../../../logistics/raw/sensors.avif). They are small and blurry: good for recognizing a part, not for reading its pin labels. The real parts may differ.

### Find these

| Sensor | Picture | How to recognize it |
| --- | --- | --- |
| BMP280 | ![BMP280](../../../logistics/raw/sensors/bmp280.png) | Tiny purple board. The pin strip is loose in the photo, so it probably needs soldering. |
| DHT11 | ![DHT11](../../../logistics/raw/sensors/dht11.png) | Light blue box with a grid of holes, on a small board. |
| LM393 light sensor | ![LM393 light sensor](../../../logistics/raw/sensors/lm393-light.png) | Blue board with a small round light sensor at the end. The photo seems to show 3 pins, so it may have no `AO`. |
| KY-018, the replacement | ![KY-018, the replacement](../../../logistics/raw/sensors/ky-018-light.png) | Black board with a small round light sensor at the end, and 3 pins. |
| SR501 | ![SR501](../../../logistics/raw/sensors/sr501.png) | White dome on a green board. |
| TTP223B | ![TTP223B](../../../logistics/raw/sensors/ttp223b-touch.png) | Square blue board with a round spiral pattern. |
| Tilt switch | ![Tilt switch](../../../logistics/raw/sensors/tilt-switch.png) | Looks like the LM393 light sensor, but with a small metal tube at the end. |

### The rest of the kit, not needed now

| | | |
| --- | --- | --- |
| Soil moisture<br>![Soil moisture](../../../logistics/raw/sensors/soil-moisture.png) | KY-008 laser<br>![KY-008 laser](../../../logistics/raw/sensors/ky-008-laser.png) | Water level<br>![Water level](../../../logistics/raw/sensors/water-level.png) |
| Voltage<br>![Voltage](../../../logistics/raw/sensors/voltage.png) | Speed<br>![Speed](../../../logistics/raw/sensors/speed.png) | KY-024 Hall<br>![KY-024 Hall](../../../logistics/raw/sensors/ky-024-hall.png) |
| DuPont cable<br>![DuPont cable](../../../logistics/raw/sensors/dupont-cable.png) | HC-SR04 ultrasonic<br>![HC-SR04 ultrasonic](../../../logistics/raw/sensors/hc-sr04.png) | SW-420 vibration<br>![SW-420 vibration](../../../logistics/raw/sensors/sw-420-vibration.png) |
| TCRT5000 tracking<br>![TCRT5000 tracking](../../../logistics/raw/sensors/tcrt5000-tracking.png) | KY-037 microphone<br>![KY-037 microphone](../../../logistics/raw/sensors/ky-037-microphone.png) | Obstacle avoidance<br>![Obstacle avoidance](../../../logistics/raw/sensors/obstacle-avoidance.png) |
| Raindrop<br>![Raindrop](../../../logistics/raw/sensors/raindrop.png) | KY-022 infrared<br>![KY-022 infrared](../../../logistics/raw/sensors/ky-022-infrared.png) | KY-003 Hall<br>![KY-003 Hall](../../../logistics/raw/sensors/ky-003-hall.png) |

## Done when

- [ ] The contents of the kits are in the inventory
- [ ] The pin labels of all six sensors are in the log below
- [ ] Missing parts are on the wishlist, or there are none

## Test

1. Compare the parts on the table with the updated inventory: every sensor, a breadboard, enough wires and a USB data cable are there.

## Log

Nothing yet.
