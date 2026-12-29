# Wiring for the servo test on the desk

One servo at a time, before anything is mounted. The wiring for Rusty itself comes with [task 05](../../missions/phase-3-drive/tasks/05-wiring-guide.md).

## First, without power

Put the round horn on the shaft, without a screw, and turn it slowly by hand, several full turns each way. It is stiff and grinds a little, because it turns the gears.

- **It goes round and round:** it is the 360° version.
- **It stops hard at some point:** don't force it. It is a 180° version, sent by mistake.

## What you need

| Part | Why |
| --- | --- |
| Holder for 4 AA batteries, and 4 batteries. A switch is handy, but not needed | 4.8 to 6.4 V, and the servo takes 3.0 to 7.2 V |
| 3 jumper wires with a pin at both ends | From the servo's plug, which has holes, to the breadboard |
| 2 jumper wires with a pin and a socket | From the ESP32 to the breadboard. All of ours are in use |
| Fuse holder with a **2 A** fuse | It cuts the power if two wires touch or the servo stays blocked. We have it |
| A free breadboard, the spare ESP32, and its cable to the Mac | We have them |

**The servo never gets its power from the Pi, the Mac or a pin of the ESP32.** An [MG996R](https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/f2017/kmv48_rp625/kmv48_rp625/kmv48_rp625/MG996RTowerPro.pdf) takes 0.5 to 0.9 A while it runs and 2.5 A when it is blocked. The servo regulator would do too, but it needs the battery module, and neither has arrived.

### A battery holder from an old toy

Take the batteries out of the toy first, and cut the wires as far from the holder as you can.

- **It must hold 4 AA or AAA batteries in one chain**, plus to minus from one to the next. With fresh batteries it then gives about 6 V. Two batteries give only 3 V, which is too little for this test. More than 4 are too many.
- **Clean contacts.** White or green crust comes from leaked batteries. Don't touch it with bare hands, and use another holder.
- **Find plus yourself.** Toys don't always use red for plus. The wire that leads to the flat contact, where the bump of the last battery touches, is plus. With a multimeter, check the voltage and which wire is plus.
- **Put the 2 A fuse into the plus wire**, right behind the holder. The leads of our fuse holder are too thick for the breadboard: twist each bare end together with the thinner wire, and wrap it in tape. A jumper wire goes from there to the `+` rail.
- **Without a switch, the fuse is the switch.** Push it in last, and pull it out to stop.
- The two bare battery wires must never touch each other. Tape them until you need them.

## Wires

Leave the switch off, or the fuse out, and the ESP32 unplugged.

| # | From | To |
| --- | --- | --- |
| 1 | Battery holder, plus, through the 2 A fuse | `+` rail |
| 2 | Battery holder, minus | `-` rail |
| 3 | Servo, **red** | `+` rail |
| 4 | Servo, **brown** | `-` rail |
| 5 | Servo, **orange** | Row 10, `a` |
| 6 | ESP32 `25`, 9th from the top on the left | Row 10, `e` |
| 7 | ESP32 `GND`, 14th from the top on the left | `-` rail |

- **Nothing goes from the `+` rail to the ESP32.** It has its power from the Mac.
- Wire 7 is needed, because without a common ground the servo doesn't understand the signal.

## Power on

1. Check wires 1 to 4 once more. Swapped, they can destroy the servo.
2. Hold the servo or tape it to the table. Nothing may be near the horn.
3. Plug in the ESP32 first, then switch the batteries on, or push the fuse in. The servo should stand still, or creep slowly.
4. The agent sends the commands. **To stop it at any time, switch the batteries off or pull the fuse.** Do that at once if something smells or gets hot.
