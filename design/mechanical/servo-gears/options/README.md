# Durable gear options

Sketches the user asked for on 2026-12-29. **Nothing is redesigned:** the [test print](../README.md#test-print) and the plan stay as they are.

![Six gear options side by side](gear-options.png)

| Option | Lasts longer because | Rework | Noise | Printing in PETG |
| --- | --- | --- | --- | --- |
| 1. Straight teeth, 8 mm wide (test print) | | None | Loudest | Easy |
| 2. Wider, 14 mm | The same force on 1.75 times the width | Each wheel 6 mm further out | The same | Easy |
| 3. Bigger teeth, module 1.5, 36 and 12 teeth | Thicker roots, about 1.5 times as strong | 36 instead of 30 mm between the axles. The big gear ends 7 to 8 mm above the floor | Louder | Easiest |
| **4. Herringbone, 12 mm wide** | 1.5 times the width, more teeth at work at once, no sideways push | Each wheel 4 mm further out. The two gears must go in together, not one after the other | Quietest | Easy, no supports |
| 5. Ring gear | More teeth at work, and the ring keeps dirt out | The axle sits 15 mm from the servo's shaft, where the servo is: new mount and bearings | Quiet | Easy |
| 6. Steel pins as the small gear's teeth | Steel hardly wears | A different gear pair, and nine 3 mm pins to buy and cut | Loud, runs less evenly | Medium: the pin holes must be exact |

Two extras fit options 1 to 5 without any rework: **rounded tooth roots,** and a **little plastic-safe grease** (silicone or PTFE). A small gear in nylon would wear less, but needs new, dry filament.

## Would the test gears already do?

Probably yes. Calculated stress at the root of the small gear's teeth, one tooth carrying everything. Solid PETG breaks at roughly 40 to 50 MPa, printed parts at less.

| Situation | Straight, 8 mm | 12 mm wide |
| --- | --- | --- |
| Carpet | 1 MPa | 1 MPa |
| Carpet, 5 % uphill | 2 MPa | 2 MPa |
| Tyres just slip | 14 MPa | 10 MPa |
| Wheel blocked, servo at full force | 23 MPa | 15 MPa |

Breaking is unlikely in normal driving. Wear, dirt, and knocks are the real risks: a blocked wheel, a fall, or pushing Rusty by hand. In [one test](https://hackaday.com/2025/07/17/this-service-life-study-really-grinds-our-gears), PETG gears outlasted PLA and ABS and ran for hundreds of thousands of turns, under a much higher load. Rusty's small gear turns about 4,400 times per km. The test isn't directly comparable, so this gives a feeling, not a lifetime.

**Pick:** straight teeth for the test. If they get noisy or worn, or if we want more margin from the start, herringbone. [How To Mechatronics' tests](https://hackaday.com/2024/06/12/studying-the-finer-points-of-3d-printed-gears) also came out in favour of herringbone.
