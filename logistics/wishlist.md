# Wishlist: what should we buy?

Parts needed for the agreed [plan](../plan/plan.md) and [design](../design/README.md).

- When the user asks to add something to the purchase list, add it here.
- Canadian sellers only.
- When the user says the order is placed, move the item to [ordered.md](./ordered.md).

Prices are in CA$, before tax and shipping, from December 24 to 30, 2026. **est** marks our own estimate, not a shop's price.

## Buy now

For driving. **The axle parts come first:** the gear and wheel test waits for them, and the lower deck waits for that test.

**Where to ask for everything here:** [Ottawa Fastener Supply](https://www.ottawafastenersupply.com/products/fasteners-anchors-ottawa/), 2205 Robertson Rd, Nepean, 613-828-5311. Saturday 8 AM to 5 PM by their website. **Call first:** their stock and their holiday hours aren't confirmed.

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Socket head cap screws M4 x 60 mm, or 65 or 70. Head 7 mm across, **not countersunk**. Wheel axles of the [servo gears](../design/mechanical/servo-gears/README.md) | 2, plus 1 or 2 spares | ~$5 est for all axle parts | Ottawa Fastener Supply. Amazon.ca delivers only after January 17, and Home Depot had no long M4 screws. Fallback: [3D Printing Canada](https://3dprintingcanada.com/a/p/products/stainless-steel-metric-thread-socket-head-cap-screw-10-packs), pack of 10, size "M4 - 60 MM", $10 shipping |
| M4 nylon lock nuts, for the axles | 2, plus 1 or 2 spares | In the line above | The same shop |
| M4 flat washers, 9 mm across, for the axles | 2, plus 1 or 2 spares | In the line above | The same shop |
| M3 washers, 8. For the caster, whose holes are about 4.5 mm wide | 1 | ~$1 est | Ottawa Fastener Supply, or a local maker store |
| M2.5 x 6 mm screws, pack of 10. At least 9: 4 for the Raspberry Pi, 1 for the tilt switch and 4 for the lidar (phase 4), which M3 doesn't fit. At most 4 mm may go into the lidar | 1 | $1.49 | [Canada Robotix](https://www.canadarobotix.com/products/843), checked 2026-12-26. Its shipping is expensive, so ask at Ottawa Fastener Supply or a local maker store first |

## Wait with these

| Item | Qty | Each | Where | Buy when |
| --- | --- | --- | --- | --- |
| [HighPi Pro 5 V fan](https://www.pishop.ca/product/highpi-pro-5v-cooling-fan/) for the Pi, 30 x 30 x 7.7 mm, screws included | 1 | $6.95 | PiShop.ca, pickup | The Pi gets too hot in the closed body |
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
| Buy now | 1.49 | 6.00 |
| Wait with these | 14.94 | – |
| Phase 4: Self-drive | 117.52 | – |
| Phase 5: Be aware | 53.82 | – |
| Phase 7: Charge itself | 2.50 | 37.00 |
| **All** | **190.27** | **43.00** |

## Optional, or only if needed

Not in the total.

| Item | Price | Buy when |
| --- | --- | --- |
| Digital caliper, metal, 150 mm, with a depth rod | ~$20 to $35 est | You want to measure parts better than the printed caliper can (about 0.5 mm). Claude recommends it, not decided yet. Canadian Tire, Princess Auto or Amazon.ca |
| Wires with a JST XH contact at one end and a female DuPont socket at the other, at least 12. Search "XH2.54 to DuPont 2.54 pre-crimped". Not confirmed on Amazon.ca | Not checked | You don't want to [solder the sensor cables](../design/wiring/board.md#the-cables-to-the-sensors) |
| [Raspberry Pi 5, 4 GB](https://www.pishop.ca/product/raspberry-pi-5-4gb/), and check the battery module can supply it | $156.85 | The [vision test](../design/phase-5-be-aware.md#what-the-vision-test-decides) or the map is too much for the Pi 3B, and the development machine is not an option |
| [ReSpeaker XVF3800 4-microphone array](https://ca.robotshop.com/products/respeaker-xmos-xvf3800-w-case-ai-powered-4-mic-array-for-clear-voice-in-noise). Check stock: last seen as "re-stocking soon" | ~$90 est | The phase 2 tests show that Rusty can't hear you from 3 m |
