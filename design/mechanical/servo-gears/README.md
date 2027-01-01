# Faster with the servos: printed gears

On 2026-12-29 the user decided that **this Rusty keeps its two servos**: motors and their parts would cost about $100 more. Faster motors are for a next robot. This replaces the motor choice in [faster-drive.md](../faster-drive.md).

**3 : 1 gears chosen by the user on 2026-12-29,** starting with the [test print](#test-print). Nothing in the body models has changed yet. Speeds are calculated from data sheets, not measured.

![Side view of the gears and a cut through the wheel axle](layout.png)

## How fast the servo turns

Our seller's exact figure isn't known. [One shop](https://protosupplies.com/product/servo-motor-mg996-360-degree-continuous-rotation/) says about 50 rpm for this kind of servo. The [data sheet](https://components101.com/node/467) gives 0.17 s for 60°, which is 59 rpm. We calculate with 53 rpm at 5 V.

**Test:** in the [desk test](../../wiring/servo-desk-test.md), mark the horn, run at full speed for 30 seconds and count the turns. Turns x 2 = rpm, so expect 25 to 30 turns. Four fresh AAA batteries give about 6 V, less while the servo runs. The servo may turn up to 20 % faster than in Rusty: measure the voltage while it runs.

## Which ratio

72 mm wheels, 1.5 kg, 5 V, 15 % lost in the gears.

| | Direct | 2 : 1 | **3 : 1** | 4 : 1 | 5.5 : 1 |
| --- | --- | --- | --- | --- | --- |
| Carpet | 0.20 m/s | 0.39 | **0.57** | 0.75 | 1.0 |
| Carpet, 5 % uphill | 0.19 m/s | 0.37 | **0.54** | 0.69 | 0.89 |
| Most torque at each wheel. Carpet needs 0.14 kg·cm, with 5 % uphill 0.27 | 9.4 | 4.0 | **2.7** | 2.0 | 1.5 |
| Slowest steady speed, a guess at 5 to 10 % of the top speed | 1 to 2 cm/s | 2 to 4 | **3 to 6** | 4 to 8 | 5 to 10 |
| Stopping distance with 0.1 s reaction | | 9 cm | **13 cm** | | 23 cm |

**3 : 1 is the best balance.** The tyres still slip before the servo is overloaded, and docking at 5 cm/s should still be possible. The two servos never turn at exactly the same speed, and gears multiply the difference: driving straight needs a correction, by the motion sensor of phase 4 or by counting wheel turns.

- **The ratio stays open.** 45 and 15 teeth, 40 and 20 (2 : 1), and 48 and 12 (4 : 1) all have their centers 30 mm apart. A new pair of gears changes the speed, not the deck.
- **6 V instead of 5 V** would add up to 20 %, about 0.68 m/s. Our regulator gives a fixed 5 V, so this needs another one. Later, if at all.
- Balance: the wheels move 20 mm forward as [planned](../balance/README.md). Full forward to full reverse then takes at least 0.26 s downhill. Set it to 0.5 s.
- By itself, Rusty keeps to about 0.2 m/s until the drop sensors [sit higher](../faster-drive.md#seeing-stairs-in-time), then about 0.5 m/s.

## Gears or a belt

Printed gears. A toothed belt is quieter and has less play, but it needs bought belts and small pulleys, about $20 more, and the noise is fine for the user.

## How it is built

- **Big gear:** has the pocket for the servo's six-armed star and its M3 screw, as planned for the wheel adapter.
- **Small gear:** one printed part with the 12 mm hex for the wheel. So the [star and hex test print](../fit-test/README.md) is still needed for both.
- **Axle:** an M4 screw through wheel, hex, gear and two ball bearings, with a lock nut. The bearings sit in a block that is part of the deck, and carry the weight. The servo no longer does.
- The servos sit behind and above the wheel axle, with their bodies pointing backwards. The picture still shows them level with it: see [Model](#model) for the current place.
- Play between the teeth is a guess until the test print.
- **With the real wheels, measured 2026-12-30:** the hex pocket lies deep inside the rim, and the gears must stay behind the wheel. So the hex between wheel and gear gets longer, about 14 mm instead of the 6 mm in the picture. The [model](#model) also shows that the 9 mm spacer isn't needed, so the axle screw becomes shorter: about 55 mm. Buy it after the [peg test](../fit-test/README.md#peg-test).
- Still missing: the screw's length, which depends on the real wheel.

### Under the deck: caster, regulator, fuse, wires and gear cover

Drawn on 2026-12-31, not printed or tried yet.

![The underside with the caster, the regulator in blue, the fuse holder in black and a strip under each pair of gears](model/deck-underside.png)

- **Caster:** four holes, 25.2 x 31.3 mm apart, in the block. M3 x 12 screws with a washer go in from below and cut their own thread, like the servos' screws. The holes in the caster's plate are wider than the screws, so they forgive about 0.7 mm.
- **Regulator:** a pocket beside the caster, open at both ends for its wires. A cable tie up to 6 mm wide holds it.
- **Fuse holder:** on the other side of the caster, cap down, in a 3 mm deep seat. To change the fuse, turn Rusty over and pull the cap off. One cable tie at each end goes through two windows, under the round end of the holder, and closes around the walls below. **The cap's small strap points outward**, away from the caster. The cap ends about 28 mm above the floor. The deck is 9 mm wider here, because the holder is long.
- **Cable ties:** ours are 10 cm long and close around about 78 mm at most. The regulator needs about 62 mm, each end of the fuse holder about 42 mm, so one tie is enough each time.
- **Wires:** an opening behind the battery, one in front of it, and one next to the motor stop switch. The servos' wires go forward through a tunnel above the axles and up through the front opening. That keeps them away from the turning axle ends.
- **Gear cover:** a strip that follows the teeth 1 mm away, from below. It is meant to keep carpet and hair out, and leaves the sides open: a wall there would use up the tire's room. Its lowest point is 25.4 mm above the floor, 1.6 mm lower than the bearing blocks. One M3 x 8 screw at each end. Print two, one of them mirrored, lying on the outer side.
- **Checks on the computer:** no parts overlap, the deck and the cover need no supports, and the deck passes the blocked-wheel test as before (2.7 times the load, target 2). Half of Rusty's weight on one cover bends it about 0.6 mm in a rough estimate, less than the 1 mm it has.

## Model

![Rusty with horns on the raised gear deck](model/horned.png)

Since 2026-12-30 the model has the **horned body**, because the user wants the horns back. `gen.py` writes the deck and the drive, then `body.py` adds changed copies of the [horned body](../bodies/horned), and `skirt.py` extends its bumpers and side flaps. The body's own model and the hornless one are untouched. In Try it, "See the gears" makes the body see-through. `cover.py` adds the gear cover. `mouth.py` runs last and adds the [face](#face-mouth-nose-and-front-sensors). `holder.py` runs before it: it draws the soldered board and its holder. The last three scripts are `front.py` (the longer front), `seats.py` (the small sensors) and `gearfix.py` (the gears in line). Without `front.py`, the shorter front with the boxed nose comes back, and `seats.py` was only tried with the longer one.

What the body needed:

- Everything above the deck sits 11 mm higher. Rusty is 190 mm tall with the lidar. The horns stay 7 mm below the lidar's beam, which is now about 179 mm above the floor, so the lidar misses anything lower than that.
- **More cover, as the user asked on 2026-12-30** ("just less revealing", without losing height). The front bumper, side flaps and rear now go all the way round and end 28 mm above the floor. The flaps cover the tires except for an arch that shows the rim. A disc in each wheel hides the gears behind the spokes. The mouth of that day has been replaced by a grille.
  - Rusty gets 3.7 mm longer and stays about as wide, 182 mm. The shell weighs about 24 g more.
  - The tires keep 3.6 mm to the flaps, the caster 19 mm or more. That was checked before the front sensors moved.
  - In the simulation Rusty drives over sills of 10, 15 and 20 mm at 0.6 m/s without tipping over.
  - The shell still fits the P1S, upside down, and needs a few small supports, as before.
  - The disc's size is a guess until the inside of a rim is measured.
- The tray's side skirts moved 5 mm in, away from the gears, and got shorter in front. The drop sensors moved 2 mm in, away from the tires, and look from about 5 cm up.
- Not done: places for the DHT11, light sensor and tilt switch. Not print files.

The deck and drive alone:

![The lower deck with servos, gears and wheels, from above, from below, from the side and from the front](model/deck.png)

[3D model with moving gears](https://claude.ai/artifact/NZEbV2NzcXrSMeGANTbvJw), private to Iman: the lower deck with servos, gears, bearings, the real wheels, the small caster and the battery module. Its Try it tab shows the gears turning, a drive with a stop, and a turn on the spot. The files are in [model](model); the scripts expect the working folder they were written in. Not a print file.

What it showed:

- The small gear keeps the length it was printed with, and its gap to the tire stays (Iman, 2027-01-01: "I'm happy with the current gap"). This replaces the wish for 4 mm and the 2.5 mm longer hex. By the model about 1.5 mm are left between gear and tire. The wheels sit 2 mm further out because of the [longer bearing block](#gears-in-line), and Rusty is about 183 mm wide. The head of the star's M3 screw would stick out 3 mm, so the gear needs a recess for it, and a shorter screw than the test print's M3 x 12.
- **The gears sit high, as the user asked on 2026-12-30.** Side by side with the wheel axle, the big gear ended 13 mm above the floor. Now the servo's shaft sits 30° up and back from the axle, still 30 mm away, and the big gear ends 28 mm above the floor. The lowest part is the bearing block, at 27 mm.
- The deck's underside goes up to 62 mm, 11 mm higher than in the bodies, so Rusty gets about 11 mm taller. The block above the caster is 19.9 mm.
- That lifts the balance point from about 76 to 89 mm (estimate, [higher.py](../balance/higher.py)). Braking forward, the caster lifts at 0.43 g instead of 0.51 g, on a 5 % downhill at 0.38 g. Full forward to full reverse at 0.6 m/s then needs at least 0.32 s there, so the planned 0.5 s still fits. Sideways it tips at 0.39 g, about 0.9 m/s in a turn of 20 cm.
- The deck's nose can stay 114 mm wide, because at its new height the tires curve away from it.
- No overlaps found in a quick check through a full turn.
- **The gears can't skip in the deck, by calculation.** With a wheel blocked and the servo at its full 1.1 N·m, the teeth push with about 50 N. The steel axle on two ball bearings bends about 0.01 mm. Its printed mount moved 0.25 mm and was too weak, with a safety factor of 1.5. After thicker bearing blocks and a tie between them it moves about 0.12 mm, with a factor of 2.2. The teeth reach 2 mm into each other. One of the two load cases is a rough estimate. Left out: play in the bearings and the servo's shaft, knocks, and the gears' own teeth. There is no room for a second support outside the small gear, because the tire passes there.
- The servo's ears rest on the mounts: 29.8 mm from its bottom to the underside of its ears, within about 0.5 mm (Iman's caliper, 2026-12-30: 32.0 mm to the ears' top, less 2.2 mm). Behind each servo 1.5 mm stay free up to the middle.
- The hex pocket is about 13.5 mm deep and the hex 12.05 mm across, from the [peg test](../fit-test/README.md#peg-test). The depth is within about 1 mm, and the gear passes close to the tire, so print the small gear alone first and try it in a wheel.
- The axle screw needs about 53 mm from under its head to the far side of the nut, with a washer under the head. So M4 x 55 just fits and M4 x 60 is the choice. This depends on where the head sits, not on the pocket's depth. An M4 screw goes through the wheel and the bearing (Iman, 2026-12-31). The lock nut sits straight on the bearing's inner ring, without a washer.

### Face: mouth, nose and front sensors

Chosen by the user on 2026-12-31, after drafts with grins and an A-shaped grille. Not printed or tried yet.

![The front without the shell: speaker below the eyes, motion sensor in front of it, distance sensor below](model/face-inside.png)

- **Mouth:** the speaker, in its own case, faces forward behind a rectangular grille of four level rows, 4 mm high. The face frame holds its rim with a 2 mm lip, four wedges follow its round ends, and the front legs of the tray stand right behind it. The model leaves only about 0.3 mm there, so try the [speaker holder test](#speaker-holder-test) first.
- **Speaker cable** (about 1 m, 3 mm thick): up behind the speaker, over the tray between the two boards, to the Pi. The rest is coiled at the back, where the speaker used to stand. Not drawn.
- **Longer front:** 12 mm longer since 2026-12-31, chosen by the user ("12 mm longer definitely is the way to go!"), so that the nose can follow the body's curve. The speaker stayed where it was, so about 12 mm more air is between it and the grille. A ring of foam there may help the sound; not tried.
- **Nose:** the motion sensor, in a flat seat inside the shell. Only its dome comes out, because its square base stops behind about 2 mm of wall. It points up by 3°. **Its three pins must be bent flat over the board once,** because the straight plug doesn't fit in front of the speaker. Below the display it is tight: about 0.3 mm in the model, if the parts on the back reach 8.2 mm. 

  **Two small screws hold its board,** an idea of the user: through its two bare holes, from behind, into two posts on the wall. They should be up to about 2 mm thick and 4 to 5 mm long, with a head of at most 4 mm, because parts sit about 2.5 mm away. About 1 mm of wall is left in front of the posts' holes, so longer screws could come through. Screw the sensor on while the shell is off: a 4 mm wide screwdriver has a straight way from behind. The holes' places come from photos (29.4 mm apart, half way up the board), so they may be off by about half a millimetre.
- **Edge above the nose:** rounded, so that the whole eyes show. The user is fine with rounded or sharp. Both install and come apart the same way. The rounded one needs about 9 cm² of supports there, the sharp one about 5 cm². For the sharp one, run `front.py --sharp`.

  ![Rounded and sharp](model/rounded-and-sharp.png)
- **Distance sensor:** in the bumper, about 34 mm above the floor and tilted up by 10°. It may pick up carpet, so test that. Its row of pins has no room above or below, so bend the pins back or solder the wires on.
- **Drop sensors:** about 42 mm above the floor, looking 30° forward under the bumper. Their holders wait for a real one (January 11).
- **Sensor bar:** a new part under the front of the deck that carries these three. One M3 x 16 screw on each side goes from below through the bar and the deck into the foot of the face frame.
- **Deck:** a notch in front for the speaker, with an arm on each side. The old holes for the face frame are gone.
- **Microphone:** plugged into the Pi, sound holes up. Six slots in the roof behind the lidar; the three on the right are straight above it. Water or crumbs can fall through them onto the Pi.
- **Checks on the computer:** no parts overlap, also with the wheels turning. The deck needs no supports and passes the blocked-wheel test at 2.3 (forward) and 3.0 (reverse) times the load, target 2. The arms beside the notch aren't tested for a bump.
- **Balance, estimate** with a guessed speaker weight of 74 g: 26 % of the weight on the caster instead of 33 %. Braking forward, the caster lifts at 0.35 g instead of 0.43 g. Full forward to full reverse on a 5 % slope needs at least 0.41 s, so 0.5 s still fits, with less to spare. The longer front takes about 1 % more off the caster, and lowers that braking limit by about 4 %. A rough estimate: 0.43 s on the slope.

### Seats for the small sensors

Drawn on 2026-12-31 from the user's caliper photos ([sizes](../printing.md#measure-first)). Not printed or tried yet.

![Places of the three sensors, without the shell](model/sensor-seats.png)

- **DHT11:** two rails in the shell's front corner on the ESP32's side, behind three slits of 2.5 mm. The board slides in from below, and a small bump on each side is meant to keep it in. It comes off with the shell, so pull its plug then. Lead its wires inwards and up, because the wheel turns about 3 cm behind the plug.
- **Light sensor:** a clip below the lidar mast, under the left roof slots. The board goes in from below with the disc up. The disc ends about 3 mm below the roof.
- **Flip sensor:** a small separate seat on the deck, above the caster. Two M3 x 8 screws from above hold the seat, and one M2.5 x 6 holds the board. The tray has only 4 mm beside the ESP32's board, so it went to the other agreed place.

### Speaker holder test

![How to try it](test/speaker-holder/how-to.png)

[rusty-speaker-holder-1.3mf](test/speaker-holder/rusty-speaker-holder-1.3mf): the lower part of the face frame, about 10 g of PETG, no supports. Not printed yet. To find out:

1. Does the speaker go in from behind, all the way to the thin ring? Does it wiggle?
2. With a ruler across the two back ends: does the speaker's back stick out past it, and how far? The tray's legs start there.

### Gears in line

![Corner 7, and both gears with their teeth in line](test/deck-corner/corner-7.png)

[rusty-deck-corner-7.3mf](test/deck-corner/rusty-deck-corner-7.3mf), about 43 g, no supports, a large 7 on the outside of the servo's back mount. Printed and built by Iman on 2027-01-01: "the teeth are matching now". The printed rod's clip kept coming out and the rod wasn't good enough, but by hand the gears run smoothly without catching, and the big gear stays clear of the block. A try with the servo running waits for the steel M4 x 60 screw. Both gears of [test/final-gears](test/final-gears) stay.

**Why:** on corner 4, with nose test 3's rod, Iman saw on 2027-01-01 that the big gear sits too far out, so the rod's small play matters more at the teeth. By Iman's photos the servo's collar is at about 42.9 mm from its bottom, not 41 mm as in the model. The height had never been measured. So star and gear sat about 2 mm too far out, and only about half of the small gear's full teeth met the big gear.

**Decision (Iman):** the bearing block gets longer towards the wheel, and both printed gears stay. Two other ways were drawn and dropped: a big gear whose teeth reach back around the star, with a longer small gear or with the printed one.

**What changed** (`gearfix.py`, runs after `seats.py`): the block is 19 mm long instead of 17, only on the outer side. The outer bearing moves out with it, so the bearings sit 14 mm apart instead of 12. The holes are those of corner 4. The wheels sit 2 mm further out than on corner 4. The gear cover starts at the longer block, and the deck's arms and the sensor bar make room for block and tire.

**Checks on the computer:** no parts overlap, also with the wheels turning. The teeth overlap over their full width. The big gear keeps about 1 mm from the block (0.4 to 1.6 mm, because the collar's height is read from photos) and 1.5 mm from the tire (0.9 to 2.1 mm). The tire keeps 2 mm or more from deck, cover, sensor bar and face, and 4 mm from the fenders. The M4 x 60 screw is long enough. Rod 2 is too: its clip sits one notch nearer the end, with about 0.5 mm of slide. The deck passes the blocked-wheel test at 2.3 (forward) and 2.9 (reverse) times the load, target 2. This is an estimate for the deck alone.

**Play at the teeth, calculated for corner 4:** about 0.65 mm in all with rod 1, 0.35 mm with rod 2, 0.2 mm with a steel M4, and about 8 % less with the longer block. Play inside the bearings isn't counted. Iman's gear test found 30.2 mm between the gears good and 30.0 and 30.4 not, so the plastic rod is a harder test than the steel screw. Proposed for the steel screw: a 9 mm long ring, 6 mm across, between the two bearings' inner rings. Then the nut can clamp everything into one stiff unit. Not drawn or asked for yet.

### Nose test

![How to try it](test/nose/how-to.png)

[rusty-nose-test-3.3mf](test/nose/rusty-nose-test-3.3mf): the nose area of the shell plus a printed test axle, about 10 g of PETG before supports. Not printed yet. The nose is upside down, like the whole shell when it prints, so its hole should come out as in the real body. It stands on two legs that the real shell doesn't have. Number 1 had no room for the square base. Number 2 was meant to stand on a foot, but the file had it upside down with the foot in the air, standing on a thin edge. Both are replaced. Optional for the nose itself: the sensor is screwed on. The back is open, so the sensor's pins can stay straight for this test. To find out:

1. Does the dome fit through, and does its square base stop against the wall?
2. Does only the dome show from the front?
3. Does anything on the board's back touch the slanted wall?
4. Do the two posts line up with the board's holes, and do the screws hold?

**Test axle** (asked for by the user, 2027-01-01): a stand-in for the M4 x 60 screw until it arrives, to turn wheel and gears **by hand only** on deck corner 4. Not for driving and not for carrying weight: PETG bends and creeps, and the rod is notched. Two rods lie flat on the plate, 3.7 mm (number 1) and 3.85 mm (number 2), because the fit in the 4 mm bearings depends on the printer. In place of a nut, a clip snaps into one of five notches, 2.5 mm apart. Its collar touches only the inner ring of the bearing. The collars of the two clips are 1 and 2.25 mm long, so one of them leaves at most about 1.5 mm of play. The clip stays within 6 mm of the middle, because the servo's beam is 6.6 mm away. Checked in the model on corner 4: clip goes in from below, and nothing touches while the wheel turns. **Length checked on 2027-01-01** with Iman's photos of a steel screw through the real wheel, gear and corner, by counting its threads: from the head's seat in the wheel to the end of the gear's collar about 26 mm (model 26.5), so about 43 to 45 mm to the inner face of the inner bearing (model 43.5). The notches cover about 41 to 51 mm, so the file stays as it is. In the photo the gear stood about 2.6 mm away from the bearing; it has to be pushed against it. The steel screw has about 94 threads on about 75 mm, so by this it is an inch screw, 6-32 x 3", and not an M3 (that would have about 150). It has about 0.6 mm of play in the bearings. To find out:

1. Which rod slides through both bearings without force?
2. Do big and small gear run freely, and does the small gear stay clear of the tire?

## Test print

![The stand with the servo, the big gear and the small gear](test/gear-test.png)

[rusty-gear-test.3mf](test/rusty-gear-test.3mf): a stand and two gears, about 44 g of PETG, no supports. It needs neither the bearings nor the wheels, so the small gear has no hex yet and turns on a printed pin.

It also comes [on one plate with the peg test](../fit-test/README.md#peg-test).

1. Stand the servo between the two blocks, its wire through the opening. Four M3 x 10 screws hold its ears and cut their own thread.
2. Drop the star into the big gear, put both on the shaft, star side down, push them all the way down and fasten them with one M3 x 12. Stop if it gets stiff. The big gear's top must end about 2 mm below the small gear's.
3. Put the small gear on post 1, 2 and 3 in turn. **Turn the big gear by its rim**, and let the small one spin freely, as in Rusty.

**Result, 2026-12-30: post 2, 30.2 mm.** Iman: post 1 is too close (it catches), post 3 is too far. The deck model now has 30.2 mm. In the simulation, a blocked wheel at full servo force moves the axle about 0.12 mm (target: under 0.3 mm); play in the bearings and the servo's shaft isn't counted.

**Next print:** [test/final-gears](test/final-gears), the big gear with a sunk screw head and the small gear with the wheel's hex (12.05 mm). It shows whether the hex goes all the way in and the gear stays clear of the tire. 

**Deck corner, the same evening:** [test/deck-corner](test/deck-corner), one real corner of the deck plus the same two gears, about 57 g, no supports. The servo goes in with four M3 x 10 screws, the star's middle screw is now an M3 x 8 because its head is sunk 3.2 mm. The wheel needs two 624ZZ bearings, an M4 screw of 55 or 60 mm and a lock nut. It tries the servo's place, the bearings' fit, the gear distance and the wheel together.

**Second version, `rusty-deck-corner-2.3mf`:** in the gear stand, Iman had to bend the base because the rubber sleeve on the servo's wire hit the mount on the way in. The first corner had the same fault; Iman stopped its print. Now the front mount has an open slot for sleeve and wire, sloped so that it prints without supports, and the mounts are 42.5 mm apart. From Iman's photos: case 41 to 41.5 mm long, sleeve 2 to 3.5 mm out, 3 to 4.5 mm high. Iman then measured its width: 5.0 mm read, about 5.5 mm. The slot was checked with 8.6 mm. Checked by sweeping the servo's outline along its whole way in, not only in its place. The two front screws sit 1 mm further out. The protector is hard plastic, not rubber (Iman), so the wire has to turn 90 degrees right behind it. In this print 5 to 6 mm are free there; since then the deck model has 8 to 9.7 mm (opening 11.1 mm deep), with the same strength. Making the slot itself 1.5 mm deeper failed the load check, so it stays.

**Result, 2026-12-31:** Iman built the second version. The servo and its wire went in, but only three screws did, and the servo sat crooked. The two front holes were wrong: 1 mm too far out and 0.6 mm too far apart on each side. The servo's ears have round holes of about 4.5 mm with a narrow neck, not open slots.

**Third version, `rusty-deck-corner-3.3mf`:** the front holes are back in line with the servo's, 49.5 mm from the back ones. The slot is reshaped to stay clear of them, and the mounts are 42 mm apart. Only the corner is in this file, about 43 g; both gears can be reused. On Iman's photo the teeth are about 3 mm from the tire instead of 1.5 mm; whether the hex was fully in isn't known yet.

**Fourth version, `rusty-deck-corner-4.3mf`, replaces the third before it was printed:** on the second corner Iman saw 2 to 2.5 mm of room between the servo and the mounts, which were 42.5 mm apart. So the case is about 40 to 40.5 mm long, as in the first measurement (39.9 mm), and the later reading of 41 to 41.5 mm was too high. The mounts are now 41.5 mm apart, leaving about 1 to 1.5 mm in all. The four screws hold the servo; the room only lets it slide in. With the wheel's grip and weight added, the load check of the deck gives a factor of 2.1 (target 2) and 0.10 mm of movement (limit 0.3 mm).

**Bearings, 2026-12-31:** the 624ZZ bearings arrived, and Iman tried them in the printed corner. The inner one, next to the servo's beam, went in with a little force. The outer one, on the gear side, didn't: too tight, though both holes were 13.1 mm in the model. Iman also saw that the beam's corner is in the way of the inner bearing. It passed only 0.1 mm away, which nobody had checked.

**Fifth version, `rusty-deck-corner-5.3mf`, replaced, don't print:** the outer hole is 13.2 mm, with 0.2 mm more on the side towards the floor. The inner one stays 13.1 mm. Both have a sloped rim. The beam is rounded with a radius of 9 mm around the axle, so a bearing and a 16 mm stick behind it get through. The servo's holes and mounts are as in the fourth version. From this version on, each test corner has its number on the outside of the servo's back mount (Iman's idea). Load check with the wheel's grip and weight: a factor of 2.3 (target 2), 0.10 mm of movement (limit 0.3 mm). Not printed yet. The fourth version can be used after sanding its outer hole by 0.1 to 0.2 mm.

**Result of the fourth version, 2026-12-31 (Iman):** the servo fits fine, so its holes and the room between the mounts are settled. Both bearing holes are tight, the inner one more this time, and not because of the beam. One side of each hole is printed slightly flat, like a D. By Iman's look it is the bottom of the hole, at the servo's level. Why isn't known. A short M4 screw goes through the rim and the bearing with hardly any wobble. Gears and wheel aren't tested together yet, because the long M4 screw and lock nut are missing. That test can be done on this corner. Iman's photos show the servo straight and the wire leaving in a gentle bend, clear of the beam. The sloped lower lip of the wire slot printed a little rough, because it hangs over. It touches nothing, so it stays as it is.

**Sixth version, `rusty-deck-corner-6.3mf`, replaced, don't print:** both bearing holes are 13.15 mm, with 45 degree flanks and a flat pocket 0.4 mm deep on the side towards the floor. That was a guess about where the flat side is, and Iman says it was the other one. Three quarters of the circle still hold the bearing in the middle. The rest is as in the fifth version, which had no room for the sag at the inner hole. Load check: a factor of 2.6 (target 2), 0.10 mm of movement (limit 0.3 mm). Never printed.

**Seventh version, `rusty-deck-corner-7.3mf`, the current one:** the fourth corner's holes, the rounded beam, and a block 2 mm longer towards the wheel. See [Gears in line](#gears-in-line).

**Decision, 2026-12-31 (Iman): the bearing holes stay as on the fourth corner,** 13.1 mm and round. The bearings go in with slight force and aren't hurt. The servo's holes print a little tight too and are also fine. The full deck has exactly these holes again, on both sides, plus the rounded beam from the fifth version. Load check of the deck with the wheel's grip and weight: a factor of 2.6 (target 2), 0.10 mm of movement (limit 0.3 mm).

![The servo and its wire on the way into the deck corner, in place, and with the gears](test/deck-corner/with-servo.jpg)

**First try, 2026-12-30:** Iman turned the small gear, and it skipped teeth. That way it has to turn the servo's whole gearbox backwards, and the tall posts on the 3 mm base swing away. In the photo the big gear also sat too high, without its middle screw. The servo's ears hung about 2 mm above the blocks (read from the photo), so M3 x 8 was too short.

A stiffer stand is ready in [test/stiffer](test/stiffer), with walls between the posts and a 6 mm base, about 53 g. Not needed, because post 2 ran well.

| Post | Between the centers |
| --- | --- |
| 1 | 30.0 mm |
| 2 | 30.2 mm |
| 3 | 30.4 mm |

**The best post is the lowest number that runs all the way round without a tight spot.** It decides the distance in the deck. Later, with power, the hole in the big gear is the mark for counting turns, and the small gear should turn three times as often.

The star's pocket has 0.1 mm of play, pocket 1 of the star test: it fits, and the star stays in when turned over (Iman, 2026-12-29). The gears are module 1 with a pressure angle of 25°, so that small gears down to 12 teeth keep full strength. `gen.py`, `gears.py` and `mesh.py` make and check them. The generator expects the working folder it was written in.

More durable shapes, as sketches: [gear options](options/README.md).

## What to buy

| Part | Price before tax |
| --- | --- |
| 4 ball bearings 624ZZ, 4 x 13 x 5 mm | [$1.95 each](https://3dprintingcanada.com/products/624zz-4-x-13-x-4-mm-ball-bearing) plus $10 shipping, $17.80. Amazon.ca has [packs of 10](https://www.amazon.ca/624ZZ-4x13x5mm-Bearing-Steel-10Pcs/dp/B0F2ZBC6TP), price not checked |
| 2 socket head screws M4 x 60 (DIN 912, head 7 mm across), 2 M4 nylon lock nuts, 2 M4 washers (9 mm across) | About $10 shipping plus a few dollars, see the [wishlist](../../../logistics/wishlist.md) |

About **$25 with tax**. The rest is PETG and the M3 kit. The kit's longest screw is 20 mm, too short for the axle. Take a wheel along to the shop and check that the screw goes through it.

## Counting wheel turns later

We already have two magnetic sensors from the sensor kit: a KY-003 and a KY-024, one for each wheel. Twelve small magnets in each big gear would give a pulse about every 6 cm of driving. That is coarse, but enough to measure distance and to compare left with right. Only the magnets are missing. Not tested: whether both work at 3.3 V.
