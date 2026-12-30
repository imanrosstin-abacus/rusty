# A faster drive: 1 m/s

**On hold since 2026-12-30: this Rusty keeps its servos,** because the motors and their parts would add about $100. The next robot gets faster motors from the start: see [what the search found](faster-motors-search.md).

The text below is the plan from 2026-12-29, when motors straight on the wheels were chosen. On that day the user found 0.19 m/s too slow, then asked for **1 m/s**, said noise is fine, and suggested a belt with printed gears. Nothing in the models, the firmware or the wishlist has changed yet. All speeds are calculated from data sheets, not measured.

1 m/s needs 265 rpm at a 72 mm wheel.

| | Fast motors straight on the wheels (recommended) | Servos with a toothed belt, 5.5 : 1 | Tank tracks |
| --- | --- | --- | --- |
| Hard floor | 1.0 m/s | 1.0 m/s | Slower than wheels with the same motors |
| Carpet | 0.97 m/s | 0.95 m/s | |
| Carpet, 5 % uphill | 0.89 m/s | 0.85 m/s | |
| Rusty measures its speed | yes | no | yes, with the motors |
| Buy | two motors, two hex adapters | two belts, two small pulleys, two axles, four bearings | motors as well, and the belt or track parts |
| Weak point | new wiring and firmware, wheels 10 mm further out on each side | servos always run flat out, and every small error in their speed is multiplied by 5.5, so slow and straight driving suffer | rubs in turns, and the ordered wheels aren't used |

A full battery gives the motors about 10 % more speed, a nearly empty one about 15 % less.

**The servos are strong enough on paper.** They give up to 1.3 W each, and carpet at 1 m/s takes about 0.4 W each. The belt fails on control, not on strength. Tracks have one real advantage: with ground contact at the front, they hardly tip forward.

## The motor

[E-S Motor, 25 mm, 12 V, 300 rpm](https://ca.robotshop.com/products/e-s-motor-dc-gearhead-brushless-motor-25mm-12v-300-rpm), brushless, driver and speed sensor built in.

| | |
| --- | --- |
| Speed | 300 rpm free, 235 rpm at its rated 1.2 kg·cm |
| Most torque | 2 kg·cm. Carpet needs 0.14 for each wheel, a 10° ramp 0.6 |
| Current | under 0.5 A rated, under 1.3 A stalled |
| Size | 25 mm across, 50 mm long, 4 mm shaft. About [95 g](https://microdcmotors.com/product/25mm-brushless-dc-gear-motor-model-nfp-jga25-2430) for a similar one |

- **Room:** two end to end need about 100 mm, and 80 mm is free with ready-made hex adapters. So each wheel moves about 10 mm outwards, level with the widest part of the shell. The motors are also 4 mm higher than the servos, so the deck sits about 3 mm higher or gets a hollow. Where the plug sits isn't known: check it before drawing the mount.
- **Hex adapters:** [4 mm shaft to 12 mm hex](https://ca.robotshop.com/products/pololu-12mm-hex-wheel-adapter-4mm-shaft-2-pack), 17 mm long.
- The slower [FIT0441](https://wiki.dfrobot.com/fit0441/) (159 rpm) would need a 2 : 1 belt for the same speed: more parts for a higher price.

## What changes in the electronics

- The motors run straight from the battery module (9 to 12.6 V) through the stop button and the **2 A fuse, which stays 2 A**: Waveshare lists the [battery output](https://waveshare.com/wiki/UPS_Module_3S) at 2 A. The 5 V regulator becomes a spare.
- **The battery itself is big enough.** Estimated current for both motors together: 0.4 A on carpet at 1 m/s, 1.1 A while speeding up within 0.4 s. Only both motors blocked at once go over 2 A, up to 2.6 A. So the firmware must start gently and switch a motor off when it gets power but doesn't turn.
- Not documented: at which current the module protects itself. If it does, the Pi may lose power too. Measure the motor current, and block a wheel only briefly, before the Pi runs from the battery.
- Each motor has three signals: speed, direction, pulses. Speed can stay on pins 25 and 26, and 13, 16, 17 and 27 are free. The pulse wires probably need pull-up resistors to 3.3 V.
- A [similar motor](https://precisionminidrives.com/product/25mm-brushless-planetary-gear-motor-model-nfp-gm25-bl2430) stops at 2.0 V or more, or with the wire loose, and runs at 0.5 V or less. So the ESP32's 3.3 V should do. Test one motor first.
- **Soldered board:** its Motors plug needs at least seven pins. The stop button sensing was made for 5 V, and **12.6 V there would damage the ESP32**, so its resistors must change.
- Firmware: new motor code, speed control from the pulses, and gentle changes of speed.

## Balance at 1 m/s

With the wheels 20 mm further forward, the new motors and the wider track, from the formulas in [balance.py](balance/balance.py).

| | Flat | 5 % downhill |
| --- | --- | --- |
| Shortest full forward to full reverse without lifting the caster | 0.44 s | 0.49 s |
| Setting to use | 0.8 s | 0.8 s |
| Stopping distance with that setting, plus 0.1 s reaction | 30 cm | 30 cm |

- **With the wheels where they are now** it would take 0.85 s, or 1.07 s downhill. The wheel move is necessary.
- **Turns:** round one stopped wheel Rusty tips at about 0.63 m/s and the motors reach 0.50 m/s. Keep to half the tipping speed: 0.3 m/s in the tightest turn, 0.5 m/s at 20 cm radius, 0.8 m/s at 50 cm. On the spot is fine at a moderate speed.
- **Driving by itself:** about 0.2 m/s with the drop sensors as drawn, about 0.5 m/s with them [higher up](#seeing-stairs-in-time). So 1 m/s is for driving by hand, away from stairs.
- **The battery** already sits low. 15 mm further back raises the braking limit only from 0.49 to 0.52 g. Moving the wheels does far more.
- **A sudden stop stays dangerous for the nose:** if both wheels locked at 1 m/s, Rusty would tip onto it. One seller describes a stop through the speed wire as an emergency brake, so a loose wire or a restarting ESP32 could do this. Test it at low speed first.
- At 1 m/s a bump has about 28 times the energy of one at 0.19 m/s. The horns, and a soft bumper, need another look.

## Seeing stairs in time

The two VL53L0X drop sensors look for edges. The lidar scans level and the ultrasonic sensor looks forward, so neither sees a step down. Estimates, with the wheels moved forward and braking as above.

| Sensors | They notice an edge ahead of the wheels at | Speed that allows, with 2 cm to spare |
| --- | --- | --- |
| As drawn: low under the nose, 30° forward | 5 to 6 cm | 0.2 m/s |
| The same place, 60° forward | 8 to 10 cm at best, with a long, faint spot | 0.4 m/s, but unreliable |
| **At the front edge, about 7 cm above the floor, 45° forward** | 11 to 13 cm | **0.5 m/s** |
| Needed for 1 m/s | over 30 cm | |

- **Mounting them higher helps more than tilting them.** The floor is then about 10 cm away along the beam. They reach about [80 cm on grey surfaces](../phase-4-self-drive.md), so grey floors leave much room.
- **Very dark or shiny floors** send back less light at an angle. How much less isn't known. The firmware must treat "no reading" as an edge: Rusty then stops for nothing at worst, instead of falling.
- Test on every floor at home, by hand at the top of a step, before Rusty drives near stairs.
- Not checked yet: a place at the front edge beside the display.

## Price

Seen on 2026-12-29 at RobotShop.ca, before tax: two motors at $24.98 and the hex adapters at $9.93 (1 pair left) make **$59.89, or $67.68 with 13 % tax**, plus shipping. The motors come from a marketplace seller, so [free shipping from $100](https://ca.robotshop.com/products/e-s-motor-dc-gearhead-brushless-motor-25mm-12v-300-rpm) probably doesn't apply. The price and the delivery time only show at checkout.

The belt drive: belts [$3.95](https://ca.robotshop.com/products/3d-printing-canada-usa-3d-printing-canada-gt2-6mm-timing-belt-loop-200mm) each, small pulleys [$5.95](https://3dprintingcanada.com/products/gt2-6-timing-belt-pulley-16t-inner-bore-5mm) each, so about $20 plus bearings, axles, tax and shipping.
