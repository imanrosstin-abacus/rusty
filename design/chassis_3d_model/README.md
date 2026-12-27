# Body and chassis

Two looks on the same chassis. Everything inside, the wheels and the face are identical, so either body fits the same parts.

| | [Horned](horned/) | [Hornless](hornless/) |
| --- | --- | --- |
| Picture | ![Horned](horned/horned.png) | ![Hornless](hornless/hornless.png) |
| 3D model | [Open](https://claude.ai/artifact/DKKEKtpFcTTuLdCnmfS3WH) | [Open](https://claude.ai/artifact/YPQX5z1Kpoec8fjwXbZvqY) |
| Microphone | In the ear at the foot of a horn | Flat in the right ear pod |
| Rear | Devil tail | Ducktail spoiler over the air vents |
| Widest part | The horns, 19 cm | The body, 18 cm |

The model links are private to their owner.

## Do not print yet

Measure these when they arrive, then correct the holes: servos, battery module, LEGO wheels, caster, display, M3 inserts, the fan with its screw holes, and the height of the Pi's heat sink. Lines marked `rough:` in the design files show each guess. Have someone qualified check the design before it is used.

## Cooling

Rusty gets a small 5 V fan (decided by the user, 2026-12-27), because the Pi reached 84.4 °C under full load with its case open.

- **Fan:** drawn for the [HighPi Pro](https://www.pishop.ca/product/highpi-pro-5v-cooling-fan/), 30 x 30 x 7.7 mm. The user hasn't confirmed or ordered it yet. It sits above the Pi and blows down on the heat sink.
- **Mount:** a printed bracket, screwed to the lidar mast with 2 M3 screws into inserts. Its slots let it move 5 mm down or 3 mm up. As drawn, it is about 6 mm above a 6 mm heat sink. It takes screw holes 24 to 25 mm apart.
- **Order:** screw the bracket to the mast before the mast goes on the tray.
- **Air:** it comes in from below, around the wheels, and leaves through 8 slots at the back, about 800 mm² in all. That is more than the fan's own opening. Each slot is 4 mm high.
- **Wires:** the fan's are only 70 mm long. It hangs right beside pins 4, 6 and 8.
- **Not tested:** how warm the Pi gets in the closed body. Repeat the load test once the body is printed.

## Charging

- **By cable:** both bodies have the charging socket at the back left. It is a round 5.5 x 2.1 mm socket, not USB, because the battery module takes 12.6 V through that plug ([Waveshare wiki](https://www.waveshare.com/wiki/UPS_Module_3S)). The module's USB-C port only gives power out. The exact socket is not chosen yet: the hole is 11.2 mm.
- **On the station:** [phase 7](../phase-7-charge-itself.md#what-the-chassis-needs) needs two metal contacts on the body. Neither model has them. There is a [proposal](../charging_station/contacts-on-rusty/README.md), not decided yet. Decide before printing, or the body must be printed again.

## Files

- `horned/project`, `hornless/project`: the design files. They are in Partdown, the format of the 3D model page.
- `source`: the scripts that write them. Change the scripts, not the design files. They need Python with numpy and scipy:

```
source/build.sh hornless hornless/project
```

The scripts write the parts and the assembly. The tests, saved views and drive simulation in `project` are edited by hand.
