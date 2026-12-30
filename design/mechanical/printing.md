# Printing

The parts are printed at home on a Bambu Lab P1S with AMS ([in use since 2026-12-28](../../logistics/inventory.md)). **Do not print yet.**

## Measure first

Start with the [fit test](fit-test/README.md), a small plate that tries the servos, display, front sensors and inserts.

Then correct the holes in the [scripts](bodies/README.md#files). Lines marked `rough:` in the design files show each guess.

- [x] Servos: body 39.9 × 20.6 mm, 54.2 mm over the ears, screw slots about 49 × 10 to 10.5 mm apart. Read from photos of a printed caliper on 2026-12-29, 0.5 mm added because it reads low, about ± 0.3 mm. The deck is corrected for them
- [ ] Servos: the round horn, and how far the wire sticks out of the case
- [x] Servos: the screw holes are fine in the fit test, 49.5 × 10 mm apart (Iman, 2026-12-29). The deck has the same spacing
- [x] Distance sensor: both eyes go through the fit test's two 16.5 mm holes, 26 mm apart. Both bodies use the same holes in the face frame. The board is about 45 mm long
- [x] Motion sensor: the dome goes through the fit test's 23.6 mm hole and its square base stays behind (Iman, 2026-12-29). Both bodies have the same hole
- [x] Battery module: the board is 60 × 93 mm, and its 3.0 mm holes are about 46 × 86 mm apart, from photos on 2026-12-29 (± 0.5 mm). It stands on four loose 6 mm spacers, for the parts under its board, and its screws go into inserts in the deck
- [ ] Battery module, cover and frame: the module came with a frame, two solid covers, long posts and screws (photo, 2026-12-29). Claude recommends one cover and the frame under the board in place of the four printed spacers, so that nothing loose can touch the contacts. The second cover and the posts stay out. Pressed together they are 4.2 to 4.7 mm (4.2 read, 2026-12-29), so the frame is a little over 2 mm, and the parts under the board hang about 1.7 mm by a photo. To check: the board lies flat on the frame. Then the module comes down about 1.5 mm and the screws become M3 × 10. The models still show the spacers
- [x] Battery module, height: 25.1 mm from the lowest parts under the board to the top of the empty holder (caliper, 24.5 mm read, 2026-12-29), and 23.9 mm from the board's underside (23.4 read, jaw on the board's edge). In the models it is still drawn 0.9 mm lower, at 84 mm above the floor and 7 mm under the tray. Correct it together with the cover and frame
- [x] Module switch, the button that comes with the module: its thread is about 12.4 mm wide (11.9 mm read). Both bodies have a 12.7 mm hole for it at the back left, in front of the charging socket. It switches the module, so it isn't the servo stop button
- [ ] Module switch: length behind the wall, drawn as 22 mm. The next part behind it is 11 mm further
- [ ] Charging socket that comes with the module: 6.7 mm read, about 7.2 mm. That may be across flattened sides, so measure again a quarter turn further. By an earlier photo it is about 8 mm. The bodies still have a hole of 11.2 mm
- [ ] LEGO wheels: the holes in the rim and how deep the spokes sit
- [ ] Caster: holes and height
- [x] Display: measured about 76.8 mm long, glass 59.4 mm. It looks the same as the MSP2402, whose [drawing](https://www.lcdwiki.com/res/MSP2402/MSP2401_Size_QD.pdf) gives a board of 77.2 × 42.7 mm, a picture of 49.0 × 36.7 mm, and four 3.2 mm holes 67.3 × 36.7 mm apart
- [x] Display, thickness and back: 6.3 mm for glass and board, 9.2 mm with the memory card slot. The plugs and the bend of the wires are taken as 25 mm behind the board, by eye from the photos. The computer tray has a slot for them on each side, so the display fits either way round
- [x] Display: the middle of the picture is 4.85 mm from the middle of the board, away from the row of pins. That is from the numbers on the drawing (9.26 mm from the edge without pins to the picture). A photo gives about 4.7 mm, and Iman saw a black strip in the old opening both ways round. The face frame now holds the board with four posts, pins on the side of the Pi. A photo of the lit screen (2026-12-29) agrees: 4 to 4.8 mm, after correcting for the glass standing 3 to 5 mm in front of the board. Without that correction the photo gives about 6 mm, which is too much
- [x] Display, which way up: in the same photo the top of the eyes points so that, seen from the front, the pins are on the left. In Rusty they are on the right, so `rotate=90` must become `rotate=270` once the display is in the body
- [ ] Display: try the [display test](fit-test/display/rusty-display-test.3mf) before printing the face frame. The picture has to be turned in the software afterwards, see [display.md](../wiring/display.md)
- [ ] M3 inserts: diameter
- [ ] Fan: screw holes
- [ ] The Pi's heat sink: height above the board
- [ ] Servo stop button, once chosen
- [x] Speaker: 43 mm high, measured on 2026-12-29. The back is a dome. It stands on its long edge with its sound holes to the grille in the back, held by a strap, and its cable is coiled in front of it
- [x] Speaker: about 84.5 mm long and 32.4 mm deep, measured on 2026-12-29. The models use 84 × 36 mm, so there is some spare room. The cable leaves through the rounded back near one side, where it has more than 20 mm to bend, below the tray
- [x] Microphone: the head is a half disc, 18.9 mm wide and about 9.8 mm long, and the whole thing is about 22 mm long. The pocket is 20 mm wide. Its holes are on one flat side: that side faces forward in the horned body, and out in the hornless one
- [x] Microphone: the head is about 7.5 mm thick, measured on 2026-12-29. It fits the 8.4 mm pocket of the horned body, and the pocket of the hornless one is open towards the inside
- [ ] Microphone cable: USB 2.0 extension, A plug to A socket, 30 cm. The way inside is about 13 cm (horned) or 9 cm (hornless), and the rest lets the shell come off with the microphone still in it. The socket's housing must be measured before the horn or ear pod is printed: there is room for about 8 × 16 mm, and many are thicker

## Settings

PETG. Either body takes about 410 g without supports. With supports and waste, expect 500 to 600 g (a guess), so one 1 kg roll is enough for one body.

Every part fits the P1S in one piece. The largest is the shell, about 181 × 212 × 120 mm, and the printer takes 256 mm each way.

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
