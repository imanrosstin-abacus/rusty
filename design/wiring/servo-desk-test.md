# Wiring for the servo test on the desk

One servo at a time, before anything is mounted. The wiring for Rusty itself comes with [task 05](../../missions/phase-3-drive/tasks/05-wiring-guide.md).

## First, without power

Put the round horn on the shaft, without a screw, and turn it slowly by hand, several full turns each way. It is stiff and grinds a little, because it turns the gears.

- **It goes round and round:** it is the 360° version.
- **It stops hard at some point:** don't force it. It is a 180° version, sent by mistake.

## What you need

| Part | Why |
| --- | --- |
| The battery case of the drone remote, and 4 AAA batteries. Fresh alkaline or charged rechargeable ones, all the same | 4.8 to 6.4 V, and the servo takes 3.0 to 7.2 V |
| The 6 loose pins of the GY-BMP280 sensor. It isn't used, and its pins aren't soldered on | They join the servo's plug, which has holes, to the breadboard |
| One 1 kΩ resistor, to cut off its two legs | Stiff ends for the thin battery wires. We have 19 to spare |
| 2 jumper wires with a pin and a socket | From the ESP32 to the breadboard. All of ours are in use, so borrow wires 5 and 6 of the [light sensor](phase-1-sense.md#the-wires), with Rusty unplugged |
| Fuse holder with a **2 A** fuse | It cuts the power if two wires touch or the servo stays blocked. We have it |
| A free breadboard, the spare ESP32, the white USB cable to the Mac, a multimeter and tape | We have them |

**The servo never gets its power from the Pi, the Mac or a pin of the ESP32.** An [MG996R](https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/f2017/kmv48_rp625/kmv48_rp625/kmv48_rp625/MG996RTowerPro.pdf) takes 0.5 to 0.9 A while it runs and 2.5 A when it is blocked.

**AAA batteries and thin wires are enough for one servo that turns freely,** in runs of up to 30 seconds. They are not enough for two servos, for a wheel on the floor, or for holding the horn. Their voltage drops while the servo runs, so we measure it then.

## The battery case

The photo shows four slots with springs at alternating ends. That fits one chain of four, about 6 V. Only the multimeter proves it.

1. **Leave the batteries out.** Tape the bare ends of the red and the black wire, each for itself. They must never touch while batteries are in.
2. Look at the contacts. White or green crust comes from leaked batteries: don't touch it, and use another case.
3. If the remote's circuit board still hangs on the battery contacts, cut it off. Only the red and the black wire stay.
4. Put the 4 batteries in, as the case shows. Take the tape off, keep the ends apart, and measure DC volts with the red probe on the red wire and the black probe on the black wire.

| It shows | Meaning |
| --- | --- |
| 4.8 to 6.6 | Good, and red is plus |
| The same with a minus sign | The wires are swapped: **black is plus.** Tell the agent, and mark them |
| About 3 | Only two batteries in a chain. Not enough: stop |
| 0, or it jumps | A battery sits the wrong way round, or a contact is loose or dirty |
| More than 7 | Too much for the servo: stop |

5. **Take the batteries out again** before you join anything.

## Join the thin wires

- Cut both legs off the resistor, close to its body. Each is a stiff wire of 2 to 3 cm.
- **Minus:** twist the bare end of the minus wire tightly around one leg, over about 1 cm, and tape it. Leave 1 cm of the leg free for the breadboard.
- **Plus:** twist the plus wire together with one lead of the fuse holder, and tape it. Twist the other lead of the fuse holder around the second leg, and tape that too. The fuse stays out.
- Pull gently on each joint. If you like to solder, solder them instead.
- **Pins for the servo:** push the 6 pins through their black plastic, against the table, until they are about equally long on both sides. Put them into rows 10 to 15 of the breadboard, in column `e`. Only the first three are used.

## Wires

Batteries and fuse out, ESP32 unplugged.

| # | From | To |
| --- | --- | --- |
| 1 | Servo plug, pushed on the pins so that **orange is on row 10**, red on 11, brown on 12 | Rows 10 to 12 |
| 2 | Battery **plus**, behind the fuse holder | Row 11, `a` |
| 3 | Battery **minus** | Row 12, `a` |
| 4 | ESP32 `25`, 9th from the top on the left | Row 10, `b` |
| 5 | ESP32 `GND`, 14th from the top on the left | Row 12, `c` |

- **Nothing goes from row 11 to the ESP32.** It has its power from the Mac.
- Wire 5 is needed, because without a common ground the servo doesn't understand the signal.
- Rows 11 and 12 are neighbors: no loose strands there.
- **Check with the multimeter on beep:** no beep between rows 11 and 12 that stays. A short one is normal.

## Power on

1. Check once more: red of the servo on plus, brown on minus. Swapped, they can destroy the servo.
2. Put the round horn on, with a piece of tape on it as a flag for counting. Hold the servo by its body or tape it to the table. Nothing may be near the horn.
3. Plug the ESP32 into the Mac first, then put the batteries in, then the fuse. The servo should stand still, or creep slowly.
4. The agent sends the commands. **To stop it at any time, pull the fuse.** Do that at once if something smells or gets hot. Never hold the horn.

## The test

For the agent, with the [test script](../../engineering/qa/servo-desk-test.py). Each step is speed:seconds. Between the 30-second runs, wait a minute for the batteries.

| Step | Command | The user |
| --- | --- | --- |
| 1. Both ways, gently | `20:2 0:2 -20:2` | Says which way it turns, seen from the horn, and whether it stands still at 0 |
| 2. Neutral, only if it creeps at 0 | Single steps, such as `1:4 2:4 -1:4` | Says at which one it stands still. One step is 5 microseconds |
| 3. Full speed forward | `100:30` | Counts the turns of the flag from start to stop |
| 4. The same again | `100:30` | Reads the volts between rows 11 and 12 after about 15 seconds |
| 5. Full speed backward | `-100:30` | Counts the turns |
| 6. Safety | `50:20` | Pulls the USB cable: the servo stops |

**Turns times 2 is the speed in rpm,** and it only counts together with the volts of step 4. In Rusty the servos get 5 V, so convert it: rpm × 5 ÷ volts. That is an estimate, good enough unless the volts are far from 5. Then the same with the second servo.

Afterwards: batteries out, and the two wires back on the light sensor.
