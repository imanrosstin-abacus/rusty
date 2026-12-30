# Wishlist: what should we buy?

Parts needed for the agreed [plan](../plan/plan.md) and [design](../design/README.md).

- When the user asks to add something to the purchase list, add it here.
- Canadian sellers only.
- When the user says the order is placed, move the item to [ordered.md](./ordered.md).

## Items

Prices and stock were checked on 2026-12-24, before tax and shipping. **est** marks our own estimate, not a shop's price.

### Phase 0: Healthy Pi

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| [HighPi Pro 5 V fan](https://www.pishop.ca/product/highpi-pro-5v-cooling-fan/), 30 x 30 x 7.7 mm, screw holes 24 mm apart, screws included. Blows on the Pi's heat sinks and can switch itself on only when the Pi is hot | 1 | $6.95 | PiShop.ca, pickup in Nepean for $2, in stock on 2026-12-26 |

### Phase 1: Sense

Nothing to buy. More jumper wires are [on their way](./ordered.md).

### Phase 2: Talk

Nothing to buy: everything is in the [inventory](./inventory.md).

### Phase 3: Drive

The wheels are [on their way](./ordered.md).

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Hook-up wire, 5 ft, red and black, stranded, 22 AWG or thicker | 2 | $1.60 | Local maker store, in person |
| Wires with sockets at both ends, 22 AWG or thicker, 10 to 15 cm, 2 red and 2 black. From the battery module to the Pi | 4 | Not checked | Local maker store, in person |
| M3 washers, 8. For the caster, whose holes are likely wider than M3 | 1 | ~$1 est | Local maker store, in person |
| M2.5 x 6 mm screws, pack of 10. 4 for the Raspberry Pi and 4 for the lidar (phase 4), which M3 doesn't fit. At most 4 mm may go into the lidar | 1 | $1.49 | [Canada Robotix](https://www.canadarobotix.com/products/843), checked 2026-12-26. Its shipping is expensive, so try the local maker store first |
| Ball bearings 624ZZ, 4 x 13 x 5 mm. For the wheel axles of the [servo gears](../design/mechanical/servo-gears/README.md) | 4 | [$1.95](https://3dprintingcanada.com/products/624zz-4-x-13-x-4-mm-ball-bearing), read 2026-12-30, stock not shown | 3D Printing Canada: $10 flat shipping for parts of Ontario, Ottawa not confirmed. Or a [pack of 10](https://www.amazon.ca/624ZZ-4x13x5mm-Bearing-Steel-10Pcs/dp/B0F2ZBC6TP) on Amazon.ca, price not checked |
| Toggle switch for the servo power, 15 A at 12 V | 1 | $7.99 | [Canadian Tire](https://www.canadiantire.ca/en/pdp/invincible-marine-brass-12v-2-position-toggle-switch-0792983p.html) |

For the [soldered board](../design/wiring/board.md) that replaces the breadboard in the body. Iman said yes on 2026-12-29 and has the tools, solder and heat-shrink tubing, but no thin wire. PiShop pages read on 2026-12-29.

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| [Blank board with holes](https://www.pishop.ca/product/5x7cm-diy-prototype-paper-pcb/), 5 x 7 cm, holes 2.54 mm apart. One is for practice. If the shop has it, take one with copper on both sides: it holds better. The page contradicts itself on this | 2 | $0.95 | PiShop.ca, pickup |
| [Sockets for the ESP32](https://www.pishop.ca/product/female-header-set-for-raspberry-pi-pico/), sold for the Raspberry Pi Pico: two with 20 holes | 1 | $1.95 | PiShop.ca, pickup |
| JST XH 2.54 mm plug kit, with wires already attached, 22 AWG, such as [this one](https://www.amazon.ca/2-54mm-Connector-Kit-Compatible-Pre-Crimped/dp/B0CM315RFP). It must include the sockets for the board. Needed now: four with 3 pins (one for practice), one with 5 and one with 6. For phase 4: three with 4 pins and one with 5 | 1 | Not checked | Amazon.ca |
| Wires with a JST XH contact at one end and a female DuPont socket at the other, about 16 cm, at least 15. They save 13 soldered joints in the sensor cables. Look for "XH2.54 to DuPont 2.54 pre-crimped", such as [these 25](https://www.amazon.com/Keszoox-Compatible-Dupont-Pre-Crimped-KS-Dup-XH-25pcs/dp/B0G64159V2) or [this kit](https://www.amazon.com/Kidisoii-Dupont2-54-Connector-Pre-Crimped-Compatible/dp/B0CMCN9CXD). Those pages are from Amazon.com: not confirmed on Amazon.ca. If a kit also has the plugs and the sockets for the board, it replaces the kit above | 1 | Not checked | Amazon.ca |
| [Thin wire for the board](https://www.pishop.ca/product/silicone-cover-stranded-core-wire-25ft-26awg-green/), 26 AWG, stranded, silicone, green, 25 ft. We need less than 1 m. The silicone doesn't melt from the iron. In [black](https://www.pishop.ca/product/silicone-cover-stranded-core-wire-25ft-26awg-black/) it is $7.95, red is out of stock (2026-12-30) | 1 | $5.95 | PiShop.ca, pickup |

### Phase 4: Self-drive

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| SLAMTEC RPLIDAR C1 | 1 | $98.57 | [RobotShop Canada](https://ca.robotshop.com/products/slamtec-rplidar-c1-360-dtof-laser-scanner) |
| LSM6DSOX motion sensor, Adafruit | 1 | $18.95 | [PiShop.ca](https://www.pishop.ca/product/adafruit-lsm6dsox-6-dof-accelerometer-and-gyroscope-stemma-qt-qwiic/) |

### Phase 5: Be aware

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Raspberry Pi Camera Module 3 Wide, after the [vision test](../missions/phase-1-sense/tasks/12-vision-test.md) | 1 | $53.82 | [Newark Canada](https://canada.newark.com/raspberry-pi/sc0874/raspberry-pi-camera-module-3-wide/dp/62AK8684), ships from the UK in 4 to 6 business days |

### Phase 7: Charge itself

For the [charging station](../design/phase-7-charge-itself.md), with metal contacts. **Don't buy yet:** first the chassis gets a place for the contacts. The charger of the ordered battery module stays with the cable, so the station needs its own.

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Small switch with a roller lever, 3 A DC or more. Gives the station power only when Rusty is on it | 1 | $2.50 | [RobotShop Canada](https://ca.robotshop.com/products/mini-microswitch-spdt-roller-lever). Check the DC rating and stock. Order it with the lidar to share the shipping |
| Brass strip, about 0.5 mm thick, for 2 flat contacts of 18 x 30 mm and 2 springs of about 14 x 60 mm | 1 | ~$10 est | Hobby or hardware store, in person |
| Schottky diode, 3 A 40 V, such as 1N5822 | 1 | ~$1 est | Electronics store, in person |
| Charger, 12.6 V 2 A, for 3 lithium-ion cells, plug 5.5 x 2.1 mm, with a Canadian safety mark (CSA, cUL or cETL). For the station | 1 | ~$20 est | Not chosen yet |
| Socket for the charger plug, 5.5 x 2.1 mm, panel mount, for the station | 1 | ~$3 est | Electronics store, in person |
| The same socket with a built-in switch that carries 2 A, for Rusty. It turns the station off when the cable is plugged in | 1 | ~$3 est | Electronics store, in person |

### Total

| Phase | Checked, CA$ | Estimated, CA$ |
| --- | --- | --- |
| Phase 0: Healthy Pi | 6.95 | – |
| Phase 1: Sense | – | – |
| Phase 2: Talk | – | – |
| Phase 3: Drive | 22.48 | 1.00 |
| Phase 4: Self-drive | 117.52 | – |
| Phase 5: Be aware | 53.82 | – |
| Phase 7: Charge itself | 2.50 | 37.00 |
| **All phases** | **203.27** | **38.00** |

## Online instead of the local maker store

The local store is cheaper for these, unless you are ordering from the shop anyway.

| Item | Price | Where |
| --- | --- | --- |
| Red and black wire pair, 18 AWG, 25 ft | $16.95 | [Sayal](https://secure.sayal.com/STORE4/prodetails.php?SKU=249532), stores around Toronto |

## Buy only if needed

| Item | Price | Buy when |
| --- | --- | --- |
| Lever connectors WAGO 221: four with two holes (221-412), two with five (221-415). A box of 28 is $31.80 on Amazon.ca (2026-12-30) | From $31.80 a box | You don't want to [solder the servo power](../design/wiring/drive.md#soldering-instead-of-lever-connectors) |
| 2x [EF90D 360° micro servo with wheel](https://www.pishop.ca/product/elecfreaks-360-digital-servo-with-wheel-and-tire-ef90d/), local pickup | $17.90 | You want to start at once. Plastic gears, and no published speed |
| 2x [70 mm servo wheel](https://www.canadarobotix.com/products/2523) | $5.98 | You don't want to print wheel adapters. It is made for 25-tooth servos of MG995 size |
| [Raspberry Pi 5, 4 GB](https://www.pishop.ca/product/raspberry-pi-5-4gb/), and check the battery module can supply it | $156.85 | The [vision test](../design/phase-5-be-aware.md#what-the-vision-test-decides) or the map is too much for the Pi 3B, and the development machine is not an option |
| [ReSpeaker XVF3800 4-microphone array](https://ca.robotshop.com/products/respeaker-xmos-xvf3800-w-case-ai-powered-4-mic-array-for-clear-voice-in-noise). Check stock: last seen as "re-stocking soon" | ~$90 est | The phase 2 tests show that Rusty can't hear you from 3 m |

## Before you buy

- The ESP32 kits contained no resistors or jumper wires. The sensor kit came with some jumper wires.
- Buy the M2.5 screws after the chassis is designed. It decides their length.
- Buy phase by phase. Later choices depend on what the earlier tests show.
- The camera is cheaper at PiShop.ca ($50.95) but was out of stock. Canada Robotix ($55.99) has it on backorder, 2 to 4 weeks.
- Buy 18650 cells only from a shop you trust. Fakes are common, and bad cells can catch fire.
