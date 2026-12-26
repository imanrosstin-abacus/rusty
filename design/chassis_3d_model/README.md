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

Measure these when they arrive, then correct the holes: servos, battery module, LEGO wheels, caster, display and M3 inserts. Lines marked `rough:` in the design files show each guess. Have someone qualified check the design before it is used.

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
