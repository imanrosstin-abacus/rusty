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
- **No place yet** for the DHT11, the light sensor ([suggestion](#where-the-light-sensor-goes)), the tilt switch, the servo regulator and the servo fuse.
- Have someone qualified check the design before it is used.

## Where the light sensor goes

A suggestion, not yet agreed with the user: **on top of the shell, towards the back, facing up**, in an open hole or behind clear plastic.

- There it sees the light of the room, not the shadow of whoever stands next to Rusty.
- The display is at the front, so its light hardly reaches the sensor.
- It must stay below the lidar's beam and out of the lidar's shadow.
- "Dark" must be [calibrated again](../../missions/phase-3-drive/tasks/11-calibrate-in-body.md) once the sensor is in its place.
