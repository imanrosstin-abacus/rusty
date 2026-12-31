# Wishlist: what should we buy?

Parts needed for the agreed [plan](../plan/plan.md) and [design](../design/README.md).

- When the user asks to add something to the purchase list, add it here.
- Canadian sellers only.
- When the user says the order is placed, move the item to [ordered.md](./ordered.md).

Prices are in CA$, before tax and shipping, from December 24 to 30, 2026. **est** marks our own estimate, not a shop's price.

## Buy now

For driving. Both are small: get them when you pass a store.

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| M3 washers, 8. For the caster, whose holes are about 4.5 mm wide | 1 | ~$1 est | Local maker store, in person |
| M2.5 x 6 mm screws, pack of 10. 4 for the Raspberry Pi and 4 for the lidar (phase 4), which M3 doesn't fit. At most 4 mm may go into the lidar | 1 | $1.49 | [Canada Robotix](https://www.canadarobotix.com/products/843), checked 2026-12-26. Its shipping is expensive, so try the local maker store first |

## Wait with these

| Item | Qty | Each | Where | Buy when |
| --- | --- | --- | --- | --- |
| [HighPi Pro 5 V fan](https://www.pishop.ca/product/highpi-pro-5v-cooling-fan/) for the Pi, 30 x 30 x 7.7 mm, screws included | 1 | $6.95 | PiShop.ca, pickup | The Pi gets too hot in the closed body |
| Socket head screws M4 x 60 mm, stainless (DIN 912, head 7 mm across), with 2 M4 nylon lock nuts and 2 M4 washers (9 mm across). Wheel axles of the [servo gears](../design/mechanical/servo-gears/README.md) | 2 | ~$5 est in packs of 10, plus shipping | [3D Printing Canada](https://3dprintingcanada.com/a/p/products/stainless-steel-metric-thread-socket-head-cap-screw-10-packs), size "M4 - 60 MM"; $10 shipping to Ontario. RobotShop has the same [screws](https://robotshop.com/products/3d-printing-canada-usa-stainless-steel-metric-thread-socket-head-cap-screw-m4-60mm-10-pack) and [lock nuts](https://ca.robotshop.com/products/3d-printing-canada-usa-stainless-steel-metric-thread-nyloc-hex-nuts-m4-10-pack). Home Depot had no long M4 screws | Now. Stock at checkout not checked |
| Toggle switch for the servo power, 15 A at 12 V | 1 | $7.99 | [Canadian Tire](https://www.canadiantire.ca/en/pdp/invincible-marine-brass-12v-2-position-toggle-switch-0792983p.html) | The kind of switch is decided: the bodies are drawn for a 16 mm push button |

## Later phases

Buy phase by phase: later choices depend on what the earlier tests show.

### Phase 4: Self-drive

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| SLAMTEC RPLIDAR C1 | 1 | $98.57 | [RobotShop Canada](https://ca.robotshop.com/products/slamtec-rplidar-c1-360-dtof-laser-scanner) |
| LSM6DSOX motion sensor, Adafruit | 1 | $18.95 | [PiShop.ca](https://www.pishop.ca/product/adafruit-lsm6dsox-6-dof-accelerometer-and-gyroscope-stemma-qt-qwiic/) |

### Phase 5: Be aware

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Raspberry Pi Camera Module 3 Wide, after the [vision test](../missions/phase-1-sense/tasks/12-vision-test.md) | 1 | $53.82 | [Newark Canada](https://canada.newark.com/raspberry-pi/sc0874/raspberry-pi-camera-module-3-wide/dp/62AK8684), ships from the UK in 4 to 6 business days |

The camera is cheaper at PiShop.ca ($50.95) but was out of stock. Canada Robotix ($55.99) has it on backorder, 2 to 4 weeks.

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

## Total

| Part of the list | Checked, CA$ | Estimated, CA$ |
| --- | --- | --- |
| Buy now | 1.49 | 1.00 |
| Wait with these | 14.94 | 5.00 |
| Phase 4: Self-drive | 117.52 | – |
| Phase 5: Be aware | 53.82 | – |
| Phase 7: Charge itself | 2.50 | 37.00 |
| **All** | **190.27** | **43.00** |

## Buy only if needed

Not in the total.

| Item | Price | Buy when |
| --- | --- | --- |
| Wires with a JST XH contact at one end and a female DuPont socket at the other, at least 12. Search "XH2.54 to DuPont 2.54 pre-crimped". Not confirmed on Amazon.ca | Not checked | You don't want to [solder the sensor cables](../design/wiring/board.md#the-cables-to-the-sensors) |
| [Raspberry Pi 5, 4 GB](https://www.pishop.ca/product/raspberry-pi-5-4gb/), and check the battery module can supply it | $156.85 | The [vision test](../design/phase-5-be-aware.md#what-the-vision-test-decides) or the map is too much for the Pi 3B, and the development machine is not an option |
| [ReSpeaker XVF3800 4-microphone array](https://ca.robotshop.com/products/respeaker-xmos-xvf3800-w-case-ai-powered-4-mic-array-for-clear-voice-in-noise). Check stock: last seen as "re-stocking soon" | ~$90 est | The phase 2 tests show that Rusty can't hear you from 3 m |
