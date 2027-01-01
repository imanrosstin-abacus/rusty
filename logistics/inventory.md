# Inventory: what do we have?

Parts that project Rusty owns and can use.

- When the user says an item has arrived, add it here and remove it from [ordered.md](./ordered.md), or from [wishlist.md](./wishlist.md) if it was never moved.
- **Qty needed** is what the agreed [plan](../plan/plan.md) and [design](../design/README.md) use, up to the last phase. Spares and optional parts don't count. Update it when the design changes.
- Parts we need but don't have are in [ordered.md](./ordered.md) and [wishlist.md](./wishlist.md), not here.

## Items

| Name | Description | In stock qty | Qty needed | Image |
| --- | --- | --- | --- | --- |
| Raspberry Pi 3B V1.2 | Rusty's main computer. | 1 | 1 | – |
| 32 GB microSD card | In the Pi. | 1 | 1 | – |
| GeeekPi power supply, 5 V 3.6 A | Powers the Pi at the desk, through its USB-C to micro USB adapter. [Tested 2026-12-26](../design/phase-0-healthy-pi.md): little to spare with USB devices, but it passed a full day on 2026-12-28. The spare. | 1 | 0 | – |
| Micro USB power supply, 5.1 V 2.5 A | [PiShop.ca](https://www.pishop.ca/product/micro-usb-power-supply-5-1v-2-5a-ul-listed-new-design/), $9.95. Has its own micro USB cable, so no adapter. Powers the Pi at the desk since 2026-12-29. [No voltage drops](../engineering/qa/pi-load-tests/README.md#startups-and-usb-devices) with the ESP32, display, speaker and microphone. | 1 | 1 | – |
| ESP32-DevKitC board, model ESP-32U | Reads the sensors and controls the motors. One goes into Rusty, the other is a spare. Both are tested. They came without accessories. The Wi-Fi antenna is external, and we have none. | 2 | 1 | ![ESP32 board with the black USB cable](./raw/photos/esp32.jpg) |
| Micro USB to USB-A cable, white | Carries data, tested. Connects the ESP32 to the Mac. Too long for inside Rusty: the short one below is for that. | 1 | 1 | – |
| Micro USB to USB-A cable, black, 15 cm | [PiShop.ca](https://www.pishop.ca/product/usb-2-0-a-male-to-micro-b-male-cable-6-inch/), $2.45. USB 2.0 data. Connects the ESP32 to the Pi inside Rusty. Label it: the untested cable below is black too. Picked up 2026-12-29, tested: readings arrive without gaps. | 1 | 1 | – |
| Micro USB to USB-A cable, black | Not proven to carry data. Probably the cable of the failed first try. Don't use it for the ESP32 until it is tested. | 1 | 0 | ![Black USB cable, plugged into an ESP32](./raw/photos/esp32.jpg) |
| Breadboard, 30 rows | Phase 1 uses one. | 3 | 1 | ![Three breadboards](./raw/sensors/breadboards.jpg) |
| DuPont cable (male to female) | Jumper wires. The phase 1 wiring uses 19. From the sensor kit. | 20 | 19 | ![DuPont cable (male to female)](./raw/sensors/dupont-cable.jpg) |
| DuPont cable (female to female) | Jumper wires for the [display](../design/wiring/display.md), which needs 8. Three of ours are the DHT11's own cable. Until [more](./ordered.md) arrive, the last male to female wire is the eighth. | 7 | 8 | – |
| 2.4-inch SPI touch display, D-FLIFE | Full color, 240×320, 3.3 V, RGB 65K. Board marked V1.3. Has touch pins and an SD card slot, whose four pins have no header. Works with 8051, AVR, PIC, ARM and STM32. Shows when Rusty is listening (phase 2). | 1 | 1 | ![Front and back of the 2.4-inch display](./raw/photos/display.jpg) |
| MG996R servo, 360° continuous, Treedix | Two of them drive Rusty (phase 3). Metal gears, 3.0 to 7.2 V, each with a bag of horns and screws. Wires: orange signal, red plus, brown ground. The box says "360° Micro Servo Motor", SKU TRX2-0052, with the listing's specs but not the model name. **Not tested yet: [check that both spin non-stop](../missions/phase-3-drive/tasks/06-servos-on-desk.md) before mounting.** Arrived 2026-12-28, $21.61. | 2 | 2 | ![Two servos with their horns, screws and box](./raw/photos/servos-360.jpg) |
| Off-road RC wheels, Rowiz | [Amazon.ca](https://www.amazon.ca/dp/B081RRPPZ5), $16.99 for four. Black with red rims, 12 mm hex, for 1:16 buggies. [Measured](../design/mechanical/printing.md#measure-first): 73 mm across the knobs, 27 mm wide. Rusty uses two (phase 3), the others are spares. Arrived 2026-12-30. | 4 | 2 | – |
| M3 screw and nut kit, Kadrick | Holds the [body](../design/mechanical/screws.md) together, which uses 41 screws and 4 nuts. Socket head, black, 12.9 steel. On the label: 40 each of 6 and 8 mm, 30 each of 10, 12, 16 and 20 mm, and 200 nuts. With a hex key, no washers. Arrived 2026-12-28, $17.74. | 1 | 1 | ![M3 kit with its label and the hex key](./raw/photos/m3-kit.jpg) |
| In-line fuse holders, Riseuvo, with 60 fuses | One goes between the battery module and the servo regulator ([phase 3](../design/phase-3-drive.md#battery)), **with a 2 A fuse**. The [charging station](../design/phase-7-charge-itself.md) needs two more, with 3 A fuses. 12-gauge leads, for ATO blade fuses. The set has fuses from 2 A to 50 A, according to the listing: check that it has 3 A ones. One holder has the 2 A fuse in it (Iman, 2026-12-31). A closed holder is about 36 mm high, 41 mm long without the wires and 15 mm thick, from three caliper photos, within about 1 mm. $14.99. | 5 | 3 | – |
| Cable ties, Stanley, 10 cm | Hold the servo regulator and the fuse holder [under the deck](../design/mechanical/servo-gears/README.md#under-the-deck-caster-regulator-fuse-wires-and-gear-cover). For bundles up to 25 mm across. Found at home 2026-12-31. | about 200 | 3 | – |
| Smoke alarm plug leads | Plug for a mains smoke alarm with black, red and white wires. No use planned. Found at home 2026-12-31. | 2 | 0 | – |
| Bambu Lab P1S AMS Combo | 3D printer with a changer for four spools. Prints [Rusty's body](../design/mechanical/printing.md). Works: it printed a first Benchy on 2026-12-28. | 1 | 1 | – |
| PETG filament: red, white and blue | In slots 1, 2 and 3 of the printer's changer. One 1 kg roll is enough for the [body](../design/mechanical/printing.md) (500 to 600 g with supports) and the charging station (about 250 g). The user photographed a 1 kg roll of red Bambu PETG Basic in the shop; the size of the other rolls is not noted. | 3 | 1 | – |
| 1 kΩ resistors | [PiShop.ca](https://www.pishop.ca/product/resistor-1k-ohm-16-watt-pth-pack-of-25/), $1.95 for 25. They lower 5 V signals to 3.3 V for the ESP32, with three each: the [motor stop switch](../design/wiring/drive.md) (phase 3) and the HC-SR04 (phase 4). 1/6 W. Picked up 2026-12-29, confirmed by photo. | 25 | 6 | ![Bag of 1 kΩ resistors, 1/6 W, pack of 25](./raw/photos/resistors-1k.jpg) |
| Mini USB microphone | [PiShop.ca](https://www.pishop.ca/product/mini-usb-microphone/), $8.95. Hears you (phase 2). Picked up 2026-12-29, [not tested yet](../missions/phase-2-talk/tasks/06-connect-sound.md). | 1 | 1 | – |
| Mini USB speaker | [PiShop.ca](https://www.pishop.ca/product/mini-external-usb-stereo-speaker/), $18.95. Rusty's voice (phase 2). Picked up 2026-12-29, [not tested yet](../missions/phase-2-talk/tasks/06-connect-sound.md). | 1 | 1 | – |
| Battery module, Waveshare UPS Module 3S | [PiShop.ca](https://www.pishop.ca/product/uninterruptible-power-supply-module-supports-charging-and-power-output-at-the-same-time-3s-5v-5a-output/), $30.95. 5 V 5 A for the Pi, and battery voltage for the servo regulator ([phase 3](../design/phase-3-drive.md#battery)). Its [cells](./ordered.md) are still on their way. Picked up 2026-12-29, not tested yet. **With it came** two frames and two cover plates (its case), a bag of spacers and screws, and [four cables](./raw/photos/battery-module-cables.jpg): the round charging socket to mount in a wall (for `INPUT`), a metal push button that stays in (for `SWITCH`), one with a white plug at both ends (for `BAT`), and one to USB-C (for `5V`). **The white plugs all look the same: go by the labels on [the back](./raw/photos/battery-module-back.jpg) of the board.** Which cable goes where follows from the labels, not tried yet. [Its charger](./raw/photos/battery-charger.jpg) is here too: 12.6 V 2 A, round plug, model RXW-0698-12.6V2A (partly hard to read). **Before first use, check it for a Canadian safety mark** ([why](../design/phase-3-drive.md#how-to-charge)): the photo shows CE and FCC, and one small round mark next to the model number that can't be read. | 1 | 1 | ![The battery module with its case, cables, button and charging socket](./raw/photos/battery-module.jpg) |
| 5 V 3 A regulator (UBEC) | [PiShop.ca](https://www.pishop.ca/product/ubec-dcdc-step-down-buck-converter-5v-3a-output/), $14.94. Feeds the two servos ([wiring](../design/wiring/drive.md)). **Input:** the thicker red and black wires with bare, tinned ends. **Output:** the thin red and black cable with a black 3-pin servo plug. Picked up 2026-12-29, confirmed by photo, not tested yet. | 1 | 1 | ![The UBEC: thick input wires on the right, thin output cable with a servo plug on the left](./raw/photos/ubec.jpg) |
| Blank board with holes, 5 x 7 cm | [PiShop.ca](https://www.pishop.ca/product/5x7cm-diy-prototype-paper-pcb/), $0.95 each. For the [soldered board](../design/wiring/board.md); the second is for practice. Green, metal rings on both sides, 18 x 24 holes, 2.54 mm apart, marked PY-5cmx7cm. Arrived 2026-12-31. | 2 | 2 | – |
| Sockets for the ESP32, 20 holes | [PiShop.ca](https://www.pishop.ca/product/female-header-set-for-raspberry-pi-pico/), $1.95 for the set, sold for the Raspberry Pi Pico. The ESP32 sits in them on the soldered board. A 3-hole socket and a 3-pin strip came with them: for soldering practice. Arrived 2026-12-31. | 2 | 2 | – |
| Thin wire, 26 AWG, green, 25 ft | [PiShop.ca](https://www.pishop.ca/product/silicone-cover-stranded-core-wire-25ft-26awg-green/), $5.95. Stranded, silicone. For the soldered board, which needs less than 1 m. Too thin for the servos and the Pi's power. Arrived 2026-12-31. | 1 | 1 | – |
| Ball bearings 624ZZ, 4 x 13 x 5 mm | Amazon.ca, uxcell, $12.49 for 15. Two for each drive wheel's axle in the [servo gears](../design/mechanical/servo-gears/README.md). Arrived 2026-12-31, 13 mm across by Iman's photo. | 15 | 4 | – |
| Cable ties, Stanley, 10 cm | Hold wires in the body. White, for bundles up to 25 mm. From a bag of 200. | About 200 | – | – |
| Plug leads of a smoke alarm | Black, red and white wire, each longer than 16 cm. The red one seems to say VW-1, 105 °C, 18 AWG. A spare for the [servo power](../design/wiring/drive.md), if the wire is stranded: not known yet. Cut the plug off first, and never use it for mains again. | 2 | 0 | – |
| MG995 servo, 180° | 55 g, high speed, metal gears. Backup only: the two 360° servos above drive Rusty. **One is taken apart, its motor is out** (Iman, 2026-12-30), so it doesn't work as a servo now. The other three are whole. | 3, plus 1 taken apart | 0 | – |
| DHT11 temperature and humidity sensor | Phase 1. From the sensor kit. | 1 | 1 | ![DHT11 temperature and humidity sensor](./raw/sensors/dht11.jpg) |
| KY-018 photosensitive sensor | Light sensor for phase 1. The labels `S` and `-` on ours are swapped. From the sensor kit. | 1 | 1 | ![KY-018 photosensitive sensor](./raw/sensors/ky-018-light.jpg) |
| Angle tilt switch sensor | Notices when Rusty is picked up or tipped over (phase 1). From the sensor kit. | 1 | 1 | ![Angle tilt switch sensor](./raw/sensors/tilt-switch.jpg) |
| HC-SR04 ultrasonic sensor | Sees obstacles in front (phase 4). From the sensor kit. | 1 | 1 | ![HC-SR04 ultrasonic sensor](./raw/sensors/hc-sr04.jpg) |
| SW-420 vibration switch sensor | Not used: the motion sensor of phase 4 should notice level lifts better. From the sensor kit. | 1 | 0 | ![SW-420 vibration switch sensor](./raw/sensors/sw-420-vibration.jpg) |
| SR501 infrared sensor (PIR motion) | Notices when someone moves nearby (phase 1), and optionally animals (phase 6). Pins `VCC`, `OUT`, `GND`: the labels are under the dome. Needs 5 V, sends 3.3 V. Board marked MH. The picture shows it without the dome, here is [the back](./raw/sensors/sr501.jpg). From the sensor kit. | 1 | 1 | ![SR501 without its dome, with the pin labels](./raw/photos/sr501.jpg) |
| TTP223B touch sensor | Notices a hand on Rusty. Was lost, found again on 2026-12-26. Not in the current design; the [original plan](../design/phase-1-sense.md#the-touch-sensor-found-again) is kept. Pins `SIG`, `VCC`, `GND`. Not tested yet. From the sensor kit. | 1 | 0 | ![TTP223B touch sensor](./raw/photos/touch.jpg) |
| GY-BMP280 pressure sensor | Its pins need soldering, not in use. From the sensor kit. | 1 | 0 | ![GY-BMP280 pressure sensor](./raw/sensors/bmp280.jpg) |
| LM393 photosensitive sensor | Only says light or dark, so we use the KY-018. From the sensor kit. | 1 | 0 | ![LM393 photosensitive sensor](./raw/sensors/lm393-light.jpg) |
| KY-037 microphone sensor | Detects sound level, can't record speech. From the sensor kit. | 1 | 0 | ![KY-037 microphone sensor](./raw/sensors/ky-037-microphone.jpg) |
| TCRT5000 tracking module (IR line tracking) | Not in the plan. From the sensor kit. | 1 | 0 | ![TCRT5000 tracking module (IR line tracking)](./raw/sensors/tcrt5000-tracking.jpg) |
| KY-022 infrared sensor (IR remote receiver) | Not in the plan. From the sensor kit. | 1 | 0 | ![KY-022 infrared sensor (IR remote receiver)](./raw/sensors/ky-022-infrared.jpg) |
| Obstacle avoidance sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![Obstacle avoidance sensor](./raw/sensors/obstacle-avoidance.jpg) |
| Speed sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![Speed sensor](./raw/sensors/speed.jpg) |
| Voltage sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![Voltage sensor](./raw/sensors/voltage.jpg) |
| KY-003 Hall magnetic sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![KY-003 Hall magnetic sensor](./raw/sensors/ky-003-hall.jpg) |
| KY-024 linear magnetic Hall sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![KY-024 linear magnetic Hall sensor](./raw/sensors/ky-024-hall.jpg) |
| Soil moisture sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![Soil moisture sensor](./raw/sensors/soil-moisture.jpg) |
| Water level sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![Water level sensor](./raw/sensors/water-level.jpg) |
| Raindrop sensor | Not in the plan. From the sensor kit. | 1 | 0 | ![Raindrop sensor](./raw/sensors/raindrop.jpg) |
| KY-008 red laser sensor (laser emitter) | Looks broken: the laser head is missing. From the sensor kit. | 1 | 0 | ![KY-008 red laser sensor (laser emitter)](./raw/sensors/ky-008-laser.jpg) |

The sensor kit is complete, with all 22 pieces. The [seller's picture](./raw/sensors.avif) shows the full kit.

## Micro USB cables

**We need two, and have both.** The white one connects the ESP32 to the Mac. The short one connects it to the Pi inside Rusty. It is black too, so don't mix it up with the untested black cable. Nothing else needs one from us:

| Part | How it connects |
| --- | --- |
| Pi, at the desk | Both power supplies, the GeeekPi one and the PiShop.ca one, have their own cable. The GeeekPi one is USB-C and needs its micro USB adapter |
| Pi, on battery | Wires from the battery module to the pin header |
| USB microphone and speaker | Plug straight into the Pi |
| Lidar | Comes with its own USB cable. Sellers disagree on whether it is micro USB or USB-C, so check the listing before ordering |
