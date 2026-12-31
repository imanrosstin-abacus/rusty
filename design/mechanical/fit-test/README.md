# Fit test

One small plate, 90 × 117 mm, about 21 g of PETG, no supports. It has the body's openings for the parts we already have. Print it before any part of the body, then correct the [scripts](../bodies/README.md#files).

![The plate from four sides](fit-test.png)

Print file: [rusty-fit-test.3mf](rusty-fit-test.3mf), for the Bambu Lab P1S. It sets 3 walls and 20% infill. The printer and the filament are picked in Bambu Studio. The file was not opened in Bambu Studio before it was saved here.

| Opening | Size | Fits if |
| --- | --- | --- |
| Servo | 41.6 × 20.6 mm, screws 49.5 × 10 mm apart | The servo drops in and M3 screws pass through all four holes |
| Distance (HC-SR04) | Two 16.5 mm holes, 26 mm apart | Both round eyes go through |
| Motion (SR501) | 23.6 mm | The dome goes through |
| Display | 50 × 37.6 mm, with a groove for the board's edge | The board matches the groove and the opening shows the whole picture |
| Inserts | 3.8, 4.0, 4.2 and 4.4 mm, 5 mm deep | To try with a soldering iron once the inserts arrive |

The plate is from before the servos were measured. The measured width, 20.6 mm, is exactly the width of its servo opening, so the servo may be tight here. In the deck, the servos have more room and a gap for the wire since 2026-12-29.

## Results, 2026-12-29

Iman printed the plate in red PETG.

- Distance sensor: fits.
- Servo: fits, and its screw holes are fine.
- Display: the board fits the marked outline, so its size is right. Nothing goes into the plate here. The board lies face down on the grooved side, and only the picture shows through the opening. The groove was drawn before we knew that the picture sits about 5.6 mm off the middle of the board, so a board placed exactly in the groove hides part of the picture. Ignore the groove, and slide the board until the opening shows the whole lit picture.
- Motion sensor: fits. The dome shows and its square base stays behind.
- Inserts: not here yet.

## Display test

**Passed, 2026-12-29:** the board fits the posts, and the whole lit picture shows, level with the borders.

![The display test from four sides](display/display-test.png)

A second small plate, 86 × 50 mm, about 8 g, no supports: [rusty-display-test.3mf](display/rusty-display-test.3mf). It has the same opening and the same four posts as the new face frame, with pegs in place of the screws. The board goes face down on the pegs, with its row of pins on the side marked PINS. It fits if the whole lit picture shows, with no black strip. The opening leaves only about 0.5 mm around the picture. Checked against a photo of the lit screen on 2026-12-29: no change needed. Not opened in Bambu Studio before it was saved here.

## Star and hex test

![The star and hex test](star/star-test.png)

A third small plate, 111 x 59 mm, about 20 g, no supports: [rusty-star-test.3mf](star/rusty-star-test.3mf). It tries the two fits of the [wheel adapter](../wheel-adapter/README.md) before the adapter is drawn:

| Number | Play around the servo's six-armed star | Peg for the wheel's 12 mm hex |
| --- | --- | --- |
| 1 | 0.1 mm | 11.7 mm |
| 2 | 0.25 mm | 11.85 mm |
| 3 | 0.4 mm | 12.0 mm |

The best pocket is the tightest one that the star drops into flat, without a hammer. The best peg is the largest one that the wheel slides onto by hand.

**Result, 2026-12-29:** the star fits pocket 1 (0.1 mm) perfectly, and falls out only when tapped from the back. The pegs were too short to reach the wheels' hex pockets (Iman, 2026-12-30), so the peg test below replaces them.

## Peg test

![Four long hex pegs](pegs/peg-test.png)

[rusty-peg-test.3mf](pegs/rusty-peg-test.3mf): four loose pegs, 24 g of PETG in all, no supports. Each has 26 mm of hex above a round handle. The pocket's floor lies at most 15.5 mm inside the rim, so they reach it.

**Or in one print with the [gear test](../servo-gears/README.md#test-print):** [rusty-gear-and-peg-test.3mf](gears-and-pegs/rusty-gear-and-peg-test.3mf), the same seven parts on one plate, about 67 g, no supports.

| Peg | Across the flats |
| --- | --- |
| 1 | 11.7 mm |
| 2 | 11.85 mm |
| 3 | 12.0 mm |
| 4 | 12.15 mm |

**Width, 2026-12-30:** peg 3 goes in with a tiny wiggle, peg 4 is too big. Printed in blue PETG at the same temperature. So the wheel hex becomes 12.05 mm across, between the two.

**Depth, 2026-12-30:** from the front of the tire to the end of peg 3's handle the caliper reads about 43.5 mm, so 44 mm with its 0.5 mm. The peg is 31 mm long and the tire 27 mm wide, so the peg's tip sits 13 mm behind the front and about 13.5 mm inside the rim's back edge (the rim is 26 mm wide, taken as centered in the tire). Within about 1 mm. Checked on the bare rim: 43.1 mm read, so 43.6 mm, which gives 13.4 mm. The axle screw's head sits 15.5 mm inside, so about 2 mm of plastic is left between them.

1. Try them in the back of a wheel. The best peg is the largest one that goes all the way in by hand.
2. Leave it in, on the bare rim, and measure from the rim's front to the end of the handle. That gives the depth of the pocket's floor: 57 mm minus the real length (31 mm for the peg, 26 mm for the rim).

Not opened in Bambu Studio before it was saved here.
