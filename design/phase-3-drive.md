# Phase 3: Drive

**Goal:** drive a small Rusty from a phone or the Mac, on battery.

## Specs

| Spec | Value | Reason |
| --- | --- | --- |
| Speed | 0.2 m/s | What the servos give. Enough for "come closer", and easy to stop safely. |
| Turning | On the spot | Narrow places |
| Steps | 5 mm | Rug edges and low thresholds |
| Running time | 2 h | A useful session |
| Control | A web page on the home Wi-Fi | No controller to buy |

## Calculation: weight

| Part | Grams |
| --- | --- |
| Printed chassis | 250 * |
| 3 cells 18650 and battery module | 201 * |
| Lidar | 110 |
| 2 servos | 110 |
| 2 LEGO wheels, 81.6 mm | 102 |
| Microphone, speaker, camera | 90 * |
| ESP32, regulator, sensors | 60 * |
| Raspberry Pi 3B | 45 |
| Caster | 30 * |
| Wiring and screws | 80 * |
| **Total** | **about 1080** |

\* Estimated. We calculate with **1.4 kg**, 30% more. Weigh the parts as they arrive.

The first draft assumed 3 kg. That was too much: strong motors needed a heavy battery and a big chassis, and that weight then seemed to call for strong motors.

## Calculation: torque

| Situation | Torque per driven wheel |
| --- | --- |
| Rolling on carpet | 0.14 kg·cm |
| 10° ramp | 0.64 kg·cm |
| The most the tyres can use before they slip | 1.20 kg·cm |

An MG996R gives 9.4 kg·cm at 4.8 V. **On the ramp it uses 7% of that.** The tyres would slip long before the servo stalls, so torque is no longer a bottleneck.

With two driven wheels and a caster, nothing scrapes sideways in a turn. That is why turning no longer needs extra torque.

## Options: drive

| Motor | Speed | Ramp uses | Verdict |
| --- | --- | --- | --- |
| **2x MG996R, 360° version** | 0.22 m/s | 7% | **Chosen.** Metal gears, nothing to convert, no motor driver needed, $24 the pair |
| 2x MG995, converted to spin | 0.22 m/s | 8% | Free, we own four. Needs opening each servo |
| 2x DM-S0306D, 360° | 0.31 m/s | 21% | Faster, about the same price, but plastic gears |
| 2x EF90D micro servo with wheel, 360° | Not published | 40% | Local pickup, but small plastic gears carry Rusty's weight |
| FS90R micro servo | 0.50 m/s | 43% | Light and faster, but plastic gears carry Rusty's weight |
| 4x Pololu gearmotors (first draft) | 0.71 m/s | 10% | Far more than needed, and expensive |

**The owned MG995s are the backup.** They are listed as 180°. To make one spin: remove the stop on the gear, and replace the position sensor with two equal resistors (2.2 kΩ).

| Wheels | For | Against |
| --- | --- | --- |
| **2 driven and a caster (chosen)** | Turns easily, 2 servos, light | Weaker on thresholds |
| 4 driven wheels | Better on thresholds; needs 0.64 kg·cm to turn, which is fine | 2 more servos, twice the servo current, scrapes in turns |

## Calculation: steps are the bottleneck

| Step | Grip the driven wheels need (we have about 0.6) | Push the 40 mm caster needs (we have 5.8 N) |
| --- | --- | --- |
| 5 mm | 0.55: works | 3.6 N: works |
| 7 mm | 0.68: doubtful | 4.8 N: works |
| 10 mm | 0.87: **stuck** | 7.1 N: **stuck** |

**Measure your door thresholds before printing.** If any are higher than 5 mm, use four driven wheels or small printed ramps.

## Remote control

There is no physical controller. Your phone or the Mac is the controller:

```
phone or Mac browser ─ Wi-Fi ─ rusty-pi on the Pi ─ USB ─ ESP32 ─ servos
```

- rusty-pi serves a page at `/drive` with forward, back, left, right and a large stop button. On the Mac the arrow keys work too.
- **Hold to drive, release to stop.** While you hold a button, the page repeats the command 10 times a second.

| If this fails | Then |
| --- | --- |
| The page closes, or Wi-Fi drops | rusty-pi stops Rusty after 300 ms |
| The Pi or the USB cable fails | The ESP32 stops the servos after 200 ms |
| Everything else | The switch on Rusty cuts the servo power |

- The page asks for a PIN, and only one person can drive at a time. Without that, anyone on your Wi-Fi could drive Rusty.
- Voice commands such as "move forward" from [phase 2](phase-2-talk.md) go through the same path and the same limits. Each one moves Rusty about 20 cm or a quarter turn, and then it stops by itself. "Wait wait wait" and "Hey Rusty" stop it earlier.

| Option | For | Against |
| --- | --- | --- |
| **Web page (chosen)** | Nothing to buy, works on any phone | Buttons on a screen, no feel |
| Bluetooth game controller | Real sticks, nicer to drive | An extra purchase and pairing. Can be added later |
| Infrared remote (we own a receiver) | No Wi-Fi needed | Must point at Rusty, and we may not own a remote |

## Battery

| Option | For | Against |
| --- | --- | --- |
| **Waveshare UPS Module 3S with 3 cells 18650 (chosen)** | Charger, protection and 5 V 5 A included; reports its charge to the Pi; can run while charging | Cells sold separately |
| UPS HAT (B), 2 cells | Smaller | A third less energy; no higher voltage for the servo regulator |
| LiPo pack (first draft) | High current | Needs its own charger, alarm and supervision; far more than needed |
| USB power bank | Simplest | Many switch off at low current, and it can't feed the servos separately |

| Cells | Parked | Driving all the time |
| --- | --- | --- |
| 2200 mAh | 2.6 h | 1.9 h |
| **2600 mAh** | 3.1 h | 2.3 h |
| 3000 mAh | 3.5 h | 2.6 h |

- Buy three identical new cells from a known brand, flat top and **shorter than 67 mm**. Cells with a built-in protection board are often too long.
- The module needs 1.4 A normally and 3.4 A at peak, of its 5 A.
- **The servos get their own regulator, fed from the module's battery voltage.** On the 5 V output, the total could reach 5.8 A.
- **Put a 2 A fuse between the module and the servo regulator.** Waveshare lists the battery output (XH2.54) at 2 A. At its full 3 A, the regulator draws about 1.9 A from nearly empty cells (9 V, 90% efficiency assumed). If the fuse blows in normal driving, measure the current before fitting a bigger one.
- Use the Pi's own power supply at the desk. It saves battery cycles.

### Battery modes

Asked for by the user on 2026-12-29. rusty-pi asks the battery module every 2 seconds for its voltage and current.

| Mode | When | Eyes | Moving |
| --- | --- | --- | --- |
| **Operational** | On battery, above 20 % | As usual | Yes |
| **Low battery** | 20 % or less for a minute | Lightning bolts, **always**: also in a conversation, when picked up, and at night | No. If Rusty is driving, it stops |
| **Charging** | The charger is plugged in, also when the battery is full | As usual, so that you see at once that the charger works | No, because of the cable |
| Unknown | No battery module was found, such as at the desk | As usual | Yes |

- **Percent is an estimate from the voltage.** A full battery has 12.6 V, and 20 % is about 10.35 V. [Task 14](../missions/phase-3-drive/tasks/14-battery-modes-on-rusty.md) measures it.
- **20 % is about 40 minutes** of standing still, by the table above with 3000 mAh cells.
- **A minute, not a moment:** the voltage drops each time the motors start.
- **Only the charger ends a low battery,** and Rusty must reach 30 %. Otherwise it would switch back and forth.
- **Charging is seen by the current.** On battery the Pi always draws much more than 0.12 A, so less than that means that the charger feeds it.
- **If a wire comes loose, the mode stays,** so that a low battery never looks fine.
- In a conversation the eyes are green around the bolts, because green shows that sound goes to the internet.

**Not planned yet:** shutting the Pi down before the battery is empty. Without it, the module cuts the power, which can damage the SD card.

### How to charge

The battery module comes with its own charger, 12.6 V 2 A. Plug it into the charging socket at the back of Rusty, which is wired to the module's round socket (5.5 x 2.1 mm).

- **Use only that charger.** A phone charger, or an ordinary 12 V adapter, is not made for this battery.
- From empty it takes about 2.3 h with Rusty off and 3.5 h with Rusty on. Rusty can stay on.
- Charge on a hard floor, away from fabric. Stay in the room for the first few charges, and stop if anything gets hot, swells or smells.
- Don't drive with the cable in.
- Check that the charger carries a Canadian safety mark (CSA, cUL or cETL). If it doesn't, replace it with a certified 12.6 V charger for 3 lithium-ion cells.

Phase 7 adds a [station](phase-7-charge-itself.md). The cable keeps working.

### Wiring the module to the Pi

Every wire is in the [wiring guide](wiring/drive.md).

A power bank on a USB cable was [not enough](../plan/plan.md#phase-0-healthy-pi) for the Pi, so the module connects straight to the Pi's pin header, without a USB cable.

- **Short, thick wires**, on two 5 V pins (2 and 4) and two ground pins (6 and 9). No thin jumper wires. At the 3.4 A peak, everything between the module and the Pi may have at most about 110 mΩ before the Pi reports undervoltage.
- **Check plus and minus with care before the first power-on.** These pins bypass the Pi's input fuse, so a mistake can destroy it.
- **One supply at a time.** Take the module's 5 V wires off the Pi before plugging in the wall supply.

## Chassis

The models, screws, cooling and printing are in the [mechanical design](mechanical/README.md).

- 3D-printed in PETG, about 18 × 18 cm, two decks. **Fits a common 22 cm printer bed in one piece.**
- Battery low and between the driven wheels, so that about 70% of the weight is on them. Less means less grip.
- Lidar on top with a free view all around.
- LEGO wheels: print an adapter with a LEGO cross axle on one side and the servo horn's screw holes on the other.
- The servo's shaft carries about 0.5 kg per wheel. If it wobbles, support the axle on the outside too.

## Safety

- Every link has its own time limit, listed under Remote control. At 0.2 m/s Rusty stops within 7 cm.
- A switch cuts the servo power. The Pi stays on.
- **Rusty can't see stairs or obstacles until phase 4.** Drive it only where you can see it, on one floor, with the stairs blocked.
- Without encoders the two servos never run equally fast. The motion sensor from phase 4 corrects this, so until then expect Rusty to drift to one side.

## Tests

1. Each servo on the desk: both directions, and it stands still at the neutral signal.
2. Pull the USB cable while driving, then turn off the phone's Wi-Fi while driving: Rusty stops both times.
3. Drive over the highest rug edge and threshold in the house.
4. Full speed back and forth for 5 minutes: no undervoltage on the Pi.
5. Weigh Rusty. Above 1.4 kg, run the calculations again.
6. Before the first drive, on battery with everything plugged in: the [load test](../engineering/qa/pi-load-tests/README.md) on the Pi. `vcgencmd get_throttled` still returns `0x0`.

## Sources

[MG996R continuous](https://www.canadarobotix.com/products/3055), [DM-S0306D](https://www.canadarobotix.com/products/1714), [EF90D](https://www.pishop.ca/product/elecfreaks-360-digital-servo-with-wheel-and-tire-ef90d/), [MG995 at 5 V and its conversion](https://learn.adafruit.com/modifying-servos-for-continuous-rotation/overview), [MG995 data](https://components101.com/motors/mg995-servo-motor), [UPS Module 3S](https://waveshare.com/wiki/UPS_Module_3S), [FS90R](https://www.pololu.com/product/2820/specs), [RPLIDAR C1 weight](https://www.slamtec.com/en/C1/Spec), [Raspberry Pi 3B weight](https://www.pololu.com/product/2759/specs), [LEGO wheel](https://www.bricklink.com/v2/catalog/catalogitem.page?P=44772c04)
