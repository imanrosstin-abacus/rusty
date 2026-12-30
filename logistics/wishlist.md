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
| [HighPi Pro 5 V fan](https://www.pishop.ca/product/highpi-pro-5v-cooling-fan/), 30 x 30 x 7.7 mm, screw holes 24 mm apart, screws included. Blows on the Pi's heat sinks and can switch itself on only when the Pi is hot. **Not yet:** the user is waiting with it (2026-12-30) | 1 | $6.95 | PiShop.ca, pickup in Nepean for $2, in stock on 2026-12-26 |

### Phase 1: Sense

Nothing to buy. More jumper wires are [on their way](./ordered.md).

### Phase 2: Talk

Nothing to buy: everything is in the [inventory](./inventory.md).

### Phase 3: Drive

The wheels are in the [inventory](./inventory.md).

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Wires with sockets at both ends, 22 AWG or thicker, 10 to 15 cm, 2 red and 2 black. From the battery module to the Pi | 4 | Not checked | Local maker store, in person |
| M3 washers, 8. For the caster, whose holes are about 4.5 mm wide | 1 | ~$1 est | Local maker store, in person |
| M2.5 x 6 mm screws, pack of 10. 4 for the Raspberry Pi and 4 for the lidar (phase 4), which M3 doesn't fit. At most 4 mm may go into the lidar | 1 | $1.49 | [Canada Robotix](https://www.canadarobotix.com/products/843), checked 2026-12-26. Its shipping is expensive, so try the local maker store first |
| M4 screws, about 60 mm, with 2 lock nuts and 4 washers. The wheel axles of the [servo gears](../design/mechanical/servo-gears/README.md). **Wait with these:** the length is certain only after the peg test | 2 | ~$5 est in all | Hardware store, in person |
| Toggle switch for the servo power, 15 A at 12 V. **Wait with this:** the bodies are drawn for a 16 mm push button, and the kind of switch isn't decided | 1 | $7.99 | [Canadian Tire](https://www.canadiantire.ca/en/pdp/invincible-marine-brass-12v-2-position-toggle-switch-0792983p.html) |

Everything for the [soldered board](../design/wiring/board.md) and the bearings for the [servo gears](../design/mechanical/servo-gears/README.md) are [on their way](./ordered.md).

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

For the [charging station](../design/phase-7-charge-itself.md), with metal contacts. **Don't buy yet:** first the chassis gets a place for the contacts. The charger of the battery module stays with the cable, so the station needs its own.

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
| Phase 3: Drive | 9.48 | 6.00 |
| Phase 4: Self-drive | 117.52 | – |
| Phase 5: Be aware | 53.82 | – |
| Phase 7: Charge itself | 2.50 | 37.00 |
| **All phases** | **190.27** | **43.00** |

## Buy only if needed

| Item | Price | Buy when |
| --- | --- | --- |
| Lever connectors WAGO 221: four with two holes (221-412), two with five (221-415). A box of 28 is $31.80 on Amazon.ca (2026-12-30) | From $31.80 a box | You don't want to [solder the servo power](../design/wiring/drive.md#soldering-instead-of-lever-connectors) |
| Wires with a JST XH contact at one end and a female DuPont socket at the other, at least 12. Search "XH2.54 to DuPont 2.54 pre-crimped". Not confirmed on Amazon.ca | Not checked | You don't want to [solder the sensor cables](../design/wiring/board.md#the-cables-to-the-sensors) |
| [Raspberry Pi 5, 4 GB](https://www.pishop.ca/product/raspberry-pi-5-4gb/), and check the battery module can supply it | $156.85 | The [vision test](../design/phase-5-be-aware.md#what-the-vision-test-decides) or the map is too much for the Pi 3B, and the development machine is not an option |
| [ReSpeaker XVF3800 4-microphone array](https://ca.robotshop.com/products/respeaker-xmos-xvf3800-w-case-ai-powered-4-mic-array-for-clear-voice-in-noise). Check stock: last seen as "re-stocking soon" | ~$90 est | The phase 2 tests show that Rusty can't hear you from 3 m |

## Before you buy

- Buy phase by phase. Later choices depend on what the earlier tests show.
- The camera is cheaper at PiShop.ca ($50.95) but was out of stock. Canada Robotix ($55.99) has it on backorder, 2 to 4 weeks.
