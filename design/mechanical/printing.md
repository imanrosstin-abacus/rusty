# Printing

The parts are printed at home on a Bambu Lab P1S with AMS ([in use since 2026-12-28](../../logistics/inventory.md)). **Do not print yet.**

## Measure first

Start with the [fit test](fit-test/README.md), a small plate that tries the servos, display, front sensors and inserts.

Then correct the holes in the [scripts](bodies/README.md#files). Lines marked `rough:` in the design files show each guess.

- [x] Servos: body 39.9 × 20.6 mm, 54.2 mm over the ears, screw slots about 49 × 10 to 10.5 mm apart. Read from photos of a printed caliper on 2026-12-29, 0.5 mm added because it reads low, about ± 0.3 mm. The deck is corrected for them. Checked 2026-12-31: in mounts 42.5 mm apart the servo has 2 to 2.5 mm of room, so the body is about 40 to 40.5 mm long
- [ ] Servos: the round horn (the loose black disc). Measured, but probably not used, see the six-armed one below
  - Measured from Iman's photos (2026-12-29, +0.5 mm included): 21.1 mm across, raised hub 9.2 mm across. Flat part 2.5 mm thick, 6.1 mm in all, so the hub stands 3.6 mm above it (about 0.3 mm)
  - Holes, read from the photo, about 0.3 mm off at most: twelve of about 1.6 mm, three on each of four sides. The middle ones are 14.6 mm apart across the center, their neighbours 3.5 mm to each side. Center hole about 3.1 mm
  - For the adapter: four screws of about 2 mm in the middle holes, on a 14.6 mm circle. The models still have three 3.3 mm holes on a 14 mm circle, which don't match. This changes together with the new wheels
- [ ] Servos, how the wheel adapter is held. Each servo came with four horns, one black center screw (about 3 mm thick, 6 mm long), four silver mounting screws (about 2.6 mm thick, too thick for the horns' holes), four rubber grommets and four brass sleeves (Iman's photo, 2026-12-29)
  - Suggested by Claude: a pocket in the adapter shaped like the six-armed horn (about 33 mm across, by the photo). Its arms carry the turning force, and one longer M3 screw through the middle into the servo's shaft holds horn and adapter, and the wheel too if its hub allows. Nothing to buy. The other way is four self-tapping screws of 2 x 8 mm into the round horn's thin plastic
  - Height from the servo's bottom to the top of the collar around the shaft: about 42.9 mm, the six-armed horn's hub rests on it. Worked out from a photo on 2027-01-01, about ± 0.6 mm
  - The shaft takes an M3 screw: Iman turned an M3 x 20 about 8 mm into it (2026-12-29, 46.3 mm from the servo's bottom to the top of the shaft, 61.5 mm to the top of the screw, +0.5 mm included). Whether it stopped there by itself isn't known, so plan 5 to 7 mm of thread in the shaft, not more
  - Six-armed horn, from Iman's photos (2026-12-29, +0.5 mm included, about 0.3 mm): arms 2.7 mm thick, 5.9 mm in all with the hub. 32.0 mm from tip to tip, perhaps up to 32.4. Outline traced from a photo from above, about 0.1 mm off: arms taper from about 7.3 mm wide at 7 mm from the middle to 5.1 mm near the tip, tips rounded with 2.5 mm radius. An M3 screw passes through its middle by hand (Iman). Next: print the [star and hex test](fit-test/README.md#star-and-hex-test)
- [x] Servos: 29.8 mm from the bottom to the underside of the ears, ears about 2.7 mm thick (Iman's caliper photos, 2026-12-30, within about 0.5 mm). In the deck model
- [x] Servos: the wire's sleeve sticks out 3 to 4 mm by a photo (2026-12-29). The deck leaves about 8 mm there. On the way in it needs the open slot in the front mount (2026-12-30)
- [x] Servos: the screw holes are fine in the fit test, 49.5 × 10 mm apart (Iman, 2026-12-29). The deck has the same spacing
- [x] Distance sensor: both eyes go through the fit test's two 16.5 mm holes, 26 mm apart. Both bodies use the same holes in the face frame. The board is about 45 mm long
- [x] Motion sensor: the dome goes through the fit test's 23.6 mm hole and its square base stays behind (Iman, 2026-12-29). Both bodies have the same hole
- [x] Motion sensor, back of its board (caliper photos, 2026-12-31): the tall parts reach about 8 mm, read by proportion from a total of 10.5 mm. The straight plug reaches about 13 to 17 mm, by proportion and not measured, and its wires bend after that. Board about 24.4 mm wide
- [x] Motion sensor, the rest (caliper photos, 2026-12-31, correction included): board about 33 × 25 mm and 1.6 mm thick. The dome's cap has a square base of about 23.5 mm, about 3 mm thick; the round dome is about 23 mm wide and about 14 mm high, both by proportion. Two bare holes of about 2 mm, one near each short side, about 29.4 mm apart (by photo)
- [x] Battery module: the board is 60 × 93 mm, and its 3.0 mm holes are about 46 × 86 mm apart, from photos on 2026-12-29 (± 0.5 mm). It stands on its own cover and two frames, and its screws go into inserts in the deck
- [x] Battery module, cover and frames: one of the module's two solid covers lies on the deck, then both frames, then the board. So nothing loose can touch the contacts, and no printed spacers are needed. On one frame the board rocked, on two it lies flat (Iman, 2026-12-29). With the board the stack is 8.2 to 8.7 mm (8.2 read), so cover and frames are drawn as 6.7 mm. The second cover and the long posts (22 mm) stay out
- [x] Battery module, height: 23.9 mm from the board's underside to the top of the empty holder (caliper, 23.4 read, 2026-12-29). In the models it ends at 85.6 mm above the floor, and the tray starts at 91 mm
- [x] Module switch, the button that comes with the module: its thread is about 12.4 mm wide (11.9 mm read). Both bodies have a 12.7 mm hole for it at the back left, in front of the charging socket. It switches the module, so it isn't the servo stop button
- [x] Module switch: 22.1 mm long in all (21.6 read), about 20 mm of it behind the rim. The wires need room to bend behind that
- [x] Charging socket that comes with the module: 8 mm thread with flat sides about 7.2 mm apart, 12 to 13 mm long, about 8.7 mm of it behind the 10.5 mm rim, from a caliper and photos on 2026-12-29 (± 0.5 mm). Both bodies have an 8.4 mm hole in a wall of 2.6 mm, because only about 6 mm of thread is left for wall and nut
- [ ] Try the holes of the charging socket and the metal button in the test block for the inserts
- [ ] Wheels: Iman wants a pair from a cheap toy RC car instead of the LEGO ones (2026-12-29). Measure the diameter, the width and the back with its axle hole. The models still show LEGO wheels
  - Diameter: 64 to 82 mm, with Iman's small caster and a block of 0 to 9 mm above it. The nearer to 82 mm, the less changes in the body. Below about 80 mm the wheel arches get smaller. 82 to 90 mm needs bigger arches
  - Steps: by the formula in [phase 3](../phase-3-drive.md), a 5 mm step needs drive wheels of about 70 mm or more
  - Decided 2026-12-29: look for wheels of 70 to 82 mm, straight on the servos. No [gears](./gear-drive-draft/README.md), and not the 56 mm LEGO wheels
  - Suggested, not ordered: wheels for the WLtoys 144001 RC car, [72 mm, 26 mm (front) or 30 mm (rear) wide, 12 mm hex](https://www.quadifyrc.com/rccarreviews/wl-toys-144001-upgrade-wheels-best-for-bashing). Sold in sets of four on Amazon.ca. Some larger sets are 43 mm wide, which is too much
  - Ordered by Iman 2026-12-29, due December 30: four Rowiz off-road wheels, 12 mm hex, for 1:16 buggies. Sizes probably from the same listing, to be confirmed on the real wheel, over the knobs of the tread: 72 mm across, 27 mm wide, rim 45 mm, 12 mm hex, 4 mm axle hole, soft rubber with foam inserts, tires not glued. It fits. Calculated: 0.19 m/s, about 5 mm lower than drawn, block above the caster about 4 mm. To measure on arrival: depth of the hex, thickness of the rim's middle, and the height under load, because foam squashes
  - **Arrived and measured, 2026-12-30,** from photos of the printed caliper, 0.5 mm added, about ± 0.5 mm: 73 mm across the knobs, 27 mm wide, bare rim 26 mm wide. With an M3 x 20 screw through the middle from the front, its tip stands 4.5 mm out of the rim's back. So the screw head sits 15.5 mm inside the back edge, if 20 mm is the length without the head and the head was all the way in. Block above the caster by the formula below: about 4.6 mm, less what the foam gives under load
  - The hex for the wheel: 12.05 mm across, from the [peg test](fit-test/README.md#peg-test). The pocket's floor is about 13.5 mm inside the rim's back edge, within 1 mm. Still to measure: the height under load
  - Iman also has two LEGO wheels, 56 x 26 mm (55.5 mm measured, 2026-12-29), with a cross axle hole and six round holes about 8 mm from the middle. With the small caster Rusty would stand 4 mm too high at the back, so the servos would have to sit 4 mm lower under the deck. Then: about 17 mm of room under the servos, steps of about 3.5 mm, 0.15 m/s, and the lidar about 9 mm lower than drawn, which is fine. New, smaller wheel arches too. Claude suggests larger wheels for the body, and these for a first driving test. Not decided
  - Width: 20 to 36 mm. There is room from 52 to 88 mm to the side of the middle
  - Back: a flat hub or solid spokes at least 26 mm across, for a printed adapter with screws. Rubber or soft tires, because hard plastic slips
- [x] Caster: decided 2026-12-29, Iman uses the small one with a black wheel from home, with a block above it that is part of the deck (Iman's idea), not a separate piece. The deck prints top side down, so the block needs no supports. Its height is set once the wheels are measured, rather a little too low, because a thin plate can add height later. Inserts in the block would let the caster come off from below. The models still show the other one
  - Plate, from Iman's photos (2026-12-29): 38 to 38.5 mm on the long side by caliper, +0.5 mm included, 32.7 mm on the short side. Holes about 31.3 x 25.2 mm apart, about 4.5 mm wide, read from three photos, about 0.5 mm off at most. Its label: 94870, 30 lb (13.6 kg). M3 with washers fits. The deck of the gear drive has these holes since 2026-12-31
  - It swivels, is about 42.1 mm high (41.6 read, 2026-12-29) and its wheel is about 32 mm across, by a photo. It turns within about 24 mm of its middle, by a photo, and the bodies leave room for 34 mm
  - It is about 9 mm lower than drawn. The block makes up for it: half the wheel's diameter + 10.2 - 42.1 mm, so none for 64 mm wheels and 9 mm for 82 mm wheels. With inserts in the block, the screws stay short
  - A second one with a grey wheel, 66 mm high, doesn't swivel, so it would scrape sideways in turns
- [x] Servo regulator (UBEC), from Iman's photos (2026-12-29, +0.5 mm included, about 0.5 mm off at most): 13.4 mm wide, 9.8 mm thick over the capacitor, hard part about 27 mm long. The clear sleeve is about 42 mm from end to end, with soft ends. Two thick input wires leave at one end, the thin output cable at the other
  - Its place: 30 x 14 x 10.5 mm, open at both ends, with about 10 mm more at each end for the sleeve and wires. It hangs under the deck, beside the caster, held by a cable tie
- [x] Soldered board, from Iman's photos (2026-12-31): 70.0 × 50.0 mm read, within about 0.5 mm. Corner holes about 2 mm, about 66 × 46 mm apart, worked out from the 2.54 mm grid. Thickness not measured, taken as 1.6 mm. A separate holder on the tray takes it, because the tray is printed upside down on its flat top
- [x] Fuse holder, from Iman's photos (2026-12-31, +0.5 mm included, about 0.5 mm off at most): 36.5 mm high with its cap, 15.4 mm thick, 40.8 mm long over the two round ends. Worked out from the same photos: body 29.5 mm long and 15.7 mm high, cap 26 mm wide, round ends 8.8 mm across. The cap's strap sticks out 9 mm on one side
- [x] DHT11 on its board (caliper photos, 2026-12-31, correction included). The seat is [drawn](servo-gears/README.md#seats-for-the-small-sensors):
  - Board 29.5 mm long without the plug, within about 0.5 mm. About 6.5 mm thick with the blue housing, a weak reading: leave 8 mm
  - By proportion: board 14.3 mm wide, leave 15.5 mm. Hole about 3.0 mm, its middle 6.3 mm from the plug end. Hold the board with a clip or peg, not by this hole
  - The plug goes about 13 mm past the lower end, then the wires bend. The pins stick out 1.5 mm at the back there: recess of 2.5 mm
  - The blue housing fills the upper 17 mm, so the slits go there
- [x] Tilt switch on its board (caliper photos, 2026-12-31, correction included). Reserve about 60 × 16 × 13 mm with plug and air:
  - 45 mm from the tip of the gold tube to the plug end, and about 8 mm thick, both within about 0.5 mm. Leave 9.5 mm
  - By proportion, within about 1 mm: board 31.5 × 14 mm, tube 13.5 mm past the end and 5 mm thick. Hole about 2.9 mm, its middle 7 mm from the plug end, so M3 may be tight
  - Wire ends stick out about 2 mm at the back: 3 mm of air below, resting on the long edges and around the hole. The plug goes about 13 mm past its end
  - The tube stands at about 9° and hangs on its two wires. Its angle decides when it triggers, so nothing may touch it: 3 mm of air around
- [x] Tilt switch: it lies level with its parts facing up, like the Pi. The user confirmed on 2026-12-31 that it gives no signal in this position. The reading gets compared the next time Rusty is on. Its seat is a small separate piece, so that its tilt can still change
- [x] Light sensor on its board (caliper photos, 2026-12-31, correction included). It stands upright under the left roof slots, disc up and plug down:
  - 24.5 mm from the tip of the disc to the plug end, and 5.5 mm thick at the pins, both within about 0.5 mm. With the plug on, leave 7 mm
  - By proportion: board 18.3 × 14.8 mm, leave 19 × 15.5 mm. Its holes are about 2.4 mm at most, too small for M3: use a clip that holds only the board
  - The disc is about 5 mm across and sticks out 6 mm, in the middle of the width. It is wider than the 4 mm slot: end it 1 to 2 mm below the roof, or widen that slot a little. Its two bare legs must not touch each other or any metal
  - About 37 mm tall with the plug, plus about 5 mm for the wires. Leave 2.5 mm behind the board near the plug for the pins
- [x] Display: measured about 76.8 mm long, glass 59.4 mm. It looks the same as the MSP2402, whose [drawing](https://www.lcdwiki.com/res/MSP2402/MSP2401_Size_QD.pdf) gives a board of 77.2 × 42.7 mm, a picture of 49.0 × 36.7 mm, and four 3.2 mm holes 67.3 × 36.7 mm apart
- [x] Display, thickness and back: 6.3 mm for glass and board, 9.2 mm with the memory card slot. The plugs and the bend of the wires are taken as 25 mm behind the board, by eye from the photos. The computer tray has a slot for them on each side, so the display fits either way round
- [x] Display: the middle of the picture is 4.85 mm from the middle of the board, away from the row of pins. That is from the numbers on the drawing (9.26 mm from the edge without pins to the picture). A photo gives about 4.7 mm, and Iman saw a black strip in the old opening both ways round. The face frame now holds the board with four posts, pins on the side of the Pi. A photo of the lit screen (2026-12-29) agrees: 4 to 4.8 mm, after correcting for the glass standing 3 to 5 mm in front of the board. Without that correction the photo gives about 6 mm, which is too much
- [x] Display, which way up: in the same photo the top of the eyes points so that, seen from the front, the pins are on the left. In Rusty they are on the right, so `rotate=90` must become `rotate=270` once the display is in the body
- [x] Display: the [display test](fit-test/display/rusty-display-test.3mf) passed (2026-12-29). The board fits the posts, and the lit picture "matches perfectly fine with the borders" (Iman). Both bodies already have the same opening and posts. The picture has to be turned in the software afterwards, see [display.md](../wiring/display.md)
- [ ] M3 inserts: diameter
- [ ] Fan: screw holes
- [ ] The Pi's heat sink: height above the board
- [ ] Servo stop button, once chosen
- [x] Speaker: 43 mm high, measured on 2026-12-29. The back is a dome. It lies on its long edge behind the [grille in the front](servo-gears/README.md#face-mouth-nose-and-front-sensors) since 2026-12-31
- [x] Speaker: about 84.5 mm long and 32.4 mm deep, measured on 2026-12-29. The models use 84 × 36 mm, so there is some spare room. The cable leaves through the rounded back near one side, where it has about 7 mm to turn upward. To be tried
- [x] Microphone: the head is a half disc, 18.9 mm wide and about 9.8 mm long, and the whole thing is about 22 mm long. The pocket is 20 mm wide. Its holes are on one flat side: that side faces forward in the horned body, and out in the hornless one
- [x] Microphone: the head is about 7.5 mm thick, measured on 2026-12-29. It fits the 8.4 mm pocket of the horned body, and the pocket of the hornless one is open towards the inside
- [x] Microphone cable: not needed for now. The microphone plugs straight into the Pi (2026-12-31): mostly covered with printed parts, it still understood every recorded sentence, though one of three wake-ups was borderline. Not tested yet with the fan running, with Rusty's own voice from the front, or inside the printed shell. If it hears too little there, the fallback is a 30 cm USB 2.0 extension (A plug to A socket) up to the horn, whose pocket stays. That socket may be at most about 8 × 16 mm
- [x] Microphone in the Pi: its sound holes face up (Iman, 2026-12-31), towards the openings in the roof above it

## What still blocks which part

As of 2026-12-31. Most parts wait for the inserts, so nothing is lost by measuring in peace.

| Part | Waits for |
| --- | --- |
| Deck | **Iman:** gears and wheel run smoothly by hand on [corner 7](servo-gears/README.md) (2027-01-01). Still open: the same with the servo running, which needs the M4 x 60 axle screw and lock nut (not bought); one real drop sensor (January 11). Since 2026-12-31 it has a notch for the speaker in front. The caster's holes, the places for the regulator, fuse and wires and the gear cover are [drawn since 2026-12-31](servo-gears/README.md#under-the-deck-caster-regulator-fuse-wires-and-gear-cover). Settled on 2026-12-31: the servo's place and holes, the bearings' holes. The inserts go into the other parts, so the deck doesn't wait for them |
| Gear covers, two | The deck, because they are screwed to it |
| Tray | Inserts |
| Holder for the [soldered board](../wiring/board.md) | Nothing, [ready to print](servo-gears/test/board-holder), about 7 g. Not tried yet |
| Lidar mast | Inserts. The lidar itself is drawn from its published size |
| Face frame | The [speaker holder test](servo-gears/README.md#speaker-holder-test) |
| Sensor bar | One real drop sensor (January 11) |
| Shell | Inserts, kind of servo stop switch, a try of the DHT11 rails, the decision on metal contacts |
| Horns or ear pods | Inserts, the choice of body |
| Gears with wheel hex | The final gears test. They replace the wheel adapters |
| Fan bracket | Heat sink height and the fan's holes. Can wait, and isn't needed without a fan |

## Settings

PETG. Either body takes about 410 g without supports. With supports and waste, expect 500 to 600 g (a guess), so one 1 kg roll is enough for one body.

Every part fits the P1S in one piece. The largest is the shell, about 183 × 227 × 131 mm in the version with gears, and the printer takes 256 mm each way.

| Part | Count | Walls | Infill | Which way up on a filament printer |
| --- | --- | --- | --- | --- |
| Deck | 1 | 4 | 25% | Top side down, no supports |
| Tray | 1 | 3 | 20% | Top side down, a few supports |
| Lidar mast | 1 | 3 | 20% | Top side down, no supports |
| Face frame | 1 | 3 | 20% | Needs some supports |
| Shell | 1 | 3 | 15% | Crown down, needs supports |
| Wheel adapter | 2 | 5 | 60% | Flat disc down, no supports |
| Fan bracket | 1 | 4 | 30% | Plate down, no supports |
| Horned: horn | 2, mirrored | 3 | 20% | Needs supports |
| Horned: tail | 1 | 4 | 30% | Needs supports |
| Hornless: ear pod | 2, mirrored | 3 | 20% | Needs supports |
| Hornless: spoiler | 1 | 3 | 20% | Needs some supports |

**The wheel adapters are the weak spot.** A printing service can make just these two in PA12 nylon. In a simulated jam of a wheel, a good PETG print held about twice the load, but a poor print could break at 0.7 times it.
