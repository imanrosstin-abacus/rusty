# Balance and tipping

The user asked (2026-12-29) whether Rusty can flip in a 45° turn or in an emergency stop, whether the small caster stays, and whether the drive wheels should move forward. `python3 balance.py` prints every number here.

![Side view with the balance point, now and with the wheels moved](balance.png)

**All of this is an estimate.** Nothing is weighed yet. Printed parts come from the model, the lidar, servos, cells and Pi from datasheets, and the speaker, caster, wheels, cables and small parts are guesses.

| | Drive wheels as drawn | 20 mm further forward |
| --- | --- | --- |
| Weight | 1.47 kg (1.4 to 1.55) | the same |
| Balance point behind the drive axle | 18 mm | 37 mm |
| Its height | 76 mm | 76 mm |
| Weight on the caster | 19 % | 32 % |
| Caster lifts when braking forward, flat | 0.24 g | 0.49 g |
| The same on a 5 % downhill | 0.19 g | 0.44 g |
| Tips backwards when braking in reverse, down a 5 % slope | 0.76 g | 0.78 g |
| Tips sideways | 0.52 g | 0.46 g |

## Turning

Top speed is about 0.19 m/s (servo datasheet, 72 mm wheels). The tightest turn at speed is round one stopped wheel, 6.6 cm.

- It would tip there at about 0.58 m/s, a momentum of 0.85 kg·m/s. The servos reach 0.10 m/s, 0.14 kg·m/s.
- That leaves more than 30 times the sideways force, with either wheel position. The angle of the turn doesn't matter, only speed and radius.

## Emergency stop

Soft rubber tyres can brake at roughly 0.7 to 1 g on a hard floor (assumed), so grip doesn't protect Rusty: it lifts before it slides. How quickly the servos reverse is not known. Full forward to full reverse at 0.19 m/s, nose-down angle:

| Time for the change | As drawn, flat | As drawn, 5 % downhill | Moved, flat | Moved, 5 % downhill |
| --- | --- | --- | --- | --- |
| 0.05 s | nose hits the floor | nose hits the floor | 4° | 5° |
| 0.1 s | 12° | nose hits the floor | 0° | 0° |
| 0.2 s | 0° | under 1° | 0° | 0° |
| 0.3 s | 0° | 0° | 0° | 0° |

A plain stop without reverse is milder: as drawn at most 5° on the flat and 7° on the slope, moved about 1°.

## Conclusions

1. **The small caster stays,** at the back.
2. **Move the drive axle from y -18 to about y -38 mm.** Turning both servos round in the same mount does it, because their shaft isn't in the middle. Not drawn yet: the wheel arches move too, the front corners of the deck need trimming beside the tyres, the servo wires leave at the other end, and the drop sensors then look about 20 mm less far ahead of the wheels. Phase 4 needs 3 cm to stop, so check that distance again.
3. **The ESP32 should take at least 0.3 s from full forward to full reverse,** also for its own emergency stop. At 0.19 m/s Rusty then stands still after about 1.5 cm. This can't help when the stop button or a fuse cuts the servo power, which is one more reason for the wheel move. Not in the firmware yet.

## Weigh these first

The **caster**, the **speaker** and **one wheel with its tyre**. Then, with everything assembled, put the caster on a kitchen scale with the drive wheels on something equally high: the scale should show about 280 g as drawn, or 470 g with the wheels moved. Less means that Rusty tips forward more easily.
