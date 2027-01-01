# Mechanical design

Everything about Rusty's body and how it goes together. The phase docs hold the decisions, and this section holds the details.

| Page | What it holds |
| --- | --- |
| [Body models](bodies/README.md) | The two bodies, horned and hornless, their 3D models and the scripts that build them. **The user hasn't chosen one yet** |
| [Screws](screws.md) | Which screw goes where, with sizes and counts |
| [Cooling](cooling.md) | The fan for the Pi, its mount and the air openings |
| [Charging](charging/README.md) | The cable socket, and the undecided proposal for metal contacts |
| [Balance](balance/README.md) | Weight, tipping limits, and why the drive wheels should move 20 mm forward |
| [Faster drive](faster-drive.md) | Motors for 1 m/s. For a next robot: this one keeps its servos |
| [Faster motors](faster-motors-search.md) | Motors found for a next robot, with sizes, prices and delivery |
| [Servo gears](servo-gears/README.md) | Printed 3 : 1 gears, about 0.55 m/s. Chosen, being tested |
| [Printing](printing.md) | What to measure first, and the settings for each part |

## How Rusty is stacked

From the floor up. Both bodies share all of it.

1. **Deck:** the servos and the caster hang below it. The battery module and the face frame stand on it. In the version with gears, the speaker is in front, in the face frame.
2. **Tray,** on four legs: the Raspberry Pi on the right, the ESP32 on its [soldered board](../wiring/board.md) on the left. The model with gears shows the board, the older ones still show the breadboard.
3. **Lidar mast,** on three legs: the lidar on top, the Pi's fan hanging below.
4. **Shell:** four screws from below hold it to the deck. It lifts straight off.

## Still open

- **Do not print yet.** Several holes are guesses until the parts arrive: see [what to measure](printing.md#measure-first).
- **Which body,** and whether it gets the metal contacts. Both must be decided before printing.
- **No screws or clips drawn yet** for the display, camera, distance sensor, motion sensor and drop sensors.
- **Small sensors:** the DHT11, the tilt switch and the light sensor have [agreed places](#where-the-small-sensors-go), but no seats drawn yet. Their sizes come first.
- Have someone qualified check the design before it is used.

## Where the small sensors go

Agreed with the user on 2026-12-31 (Toronto time). The seats are drawn once the [sizes](printing.md#measure-first) are known. Each needs about 15 mm behind its pins for the plug.

| Sensor | Place | Watch out for |
|---|---|---|
| DHT11 (temperature) | In the closed front corner on the ESP32's side, behind a few small slits like the vents | Blue grid towards the slits. Its plug must come off when the shell is lifted |
| Tilt switch (flip) | Flat on the tray next to the ESP32's board, one screw through its hole. If there is no room, the free area at the back of the deck | Firm and level. Needs no opening |
| KY-018 (light) | Right under the left slots in the roof, board upright with the plug down, light-sensitive part up and as close to a slot as possible | Fixed to the mast or the tray, not to the shell |

Under the roof slots the light sensor sees the light of the room, and the display's light hardly reaches it. "Dark" must be [calibrated again](../../missions/phase-3-drive/tasks/11-calibrate-in-body.md) once the sensor is in its place.
