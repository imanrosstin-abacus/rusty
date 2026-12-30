# A faster drive: proposal

**Not decided.** On 2026-12-29 the user found 0.19 m/s too slow. Nothing in the models, the firmware or the wishlist has changed yet.

| | Two brushless gear motors (recommended) | Printed 3:1 gears on the servos | Servos as they are |
| --- | --- | --- | --- |
| Speed on carpet, 72 mm wheels | 0.52 m/s, from 0.60 (full battery) to 0.45 (nearly empty) | about 0.5 m/s | 0.19 m/s |
| Most torque for each wheel (carpet needs 0.14 kg·cm, a 10° ramp 0.6) | 2.4 kg·cm | about 2.7 kg·cm | 9.4 kg·cm |
| Speed measured by Rusty | yes, a pulse every 0.8 mm | no | no |
| Buy | two motors, two hex adapters | four ball bearings, two axles | nothing |
| Weak point | how hard it brakes is not documented | play, noise and wear; big gears under the deck | slow |

## The motor

[DFRobot FIT0441](https://wiki.dfrobot.com/fit0441/): 12 V, 159 rpm, 45:1 gears, **driver and speed sensor built in**, 0.7 A when stalled ([DFRobot](https://dfrobot.com/product-1364.html)), 4 mm shaft, 25 mm across ([DigiKey](https://www.digikey.ca/en/products/detail/dfrobot/FIT0441/6588579)).

- **It fits, just.** A [very similar motor](https://rcdrone.top/products/chihai-gm25-bldc2418-brushless-dc-gear-motor) is 39 mm long and weighs 69 g. Two end to end need 78 mm, and about 80 mm is free between the wheels with ready-made hex adapters. Common brushed motors with a sensor, such as [Pololu's 25D](https://www.pololu.com/product/4865), are 67 mm long, so two don't fit in one line.
- It is 25 mm high where the servo is 20.6 mm. The deck must sit about 3 mm higher or get a hollow.
- **Hex adapters:** [4 mm shaft to 12 mm hex](https://www.pololu.com/product/2684), 17 mm long, with an M4 screw for the wheel.

## What changes in the electronics

- The motors run straight from the battery module (9 to 12.6 V) through the 2 A fuse and the stop button. Both stalled take 1.4 A. The 5 V regulator becomes a spare.
- Each motor has three signals: speed, direction, pulses. Speed can stay on pins 25 and 26. Direction and pulses need four more: 13, 16, 17 and 27 are free. The pulse wires need pull-up resistors to 3.3 V.
- The similar motor stops at 2.0 V or more, or with the wire loose, and runs at 0.5 V or less. So the ESP32's 3.3 V should do. DFRobot itself only says 0 to 5 V: test one motor first.
- **Soldered board:** its Motors plug has six pins and needs at least seven. The stop button sensing was made for 5 V, and **12.6 V there would damage the ESP32**, so its resistors must change.
- Firmware: new motor code, speed control from the pulses, and a gentle change of speed.

## Balance at the higher speed

From [balance.py](balance/balance.py), wheels 20 mm further forward. Small changes in weight are not included.

| | 0.5 m/s | 0.6 m/s |
| --- | --- | --- |
| Shortest full forward to full reverse without lifting the caster, flat | 0.21 s | 0.25 s |
| The same, 5 % downhill | 0.23 s | 0.28 s |

- **Set it to 0.5 s.** With the wheels where they are now it would take 0.53 to 0.64 s downhill, so the wheel move becomes necessary.
- Rusty then needs about 6 cm to stop from 0.5 m/s, plus about 5 cm for a reaction time of 0.1 s.
- **That is too far for the drop sensors,** which will look about 4 cm ahead of the wheels. Near stairs, and whenever Rusty drives by itself, the limit stays at about 0.2 m/s until they look further ahead.
- Tightest turn, round one stopped wheel: the motors reach 0.28 m/s and Rusty tips at 0.54 m/s. A limit of 0.25 m/s leaves over four times the sideways force.
- If the stop button cuts the power, Rusty rolls out. How far must be measured.

## Price

Seen on 2026-12-29, before tax.

| Shop | Motors | Hex adapters | Shipping |
| --- | --- | --- | --- |
| [RobotShop.ca](https://ca.robotshop.com/products/12v-159rpm-3333oz-in-brushless-dc-gearmotor) | 2 x $28.43, only 2 left | [$9.93 the pair](https://ca.robotshop.com/products/pololu-12mm-hex-wheel-adapter-4mm-shaft-2-pack), 1 left | Shown at checkout, free from $100 |
| [DigiKey.ca](https://www.digikey.ca/en/products/detail/dfrobot/FIT0441/6588579) | 2 x $31.93, 459 in stock | not checked | $15, [free from $100](https://www.digikey.ca/en/help-support/delivery-information/delivery-time-and-cost) |

RobotShop: $66.79, or $75.47 with 13 % tax, plus shipping.
