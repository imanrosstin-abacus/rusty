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

## Contacts for the charging station

**Draft, waiting for the user's opinion.** Both bodies have the two contacts of [phase 7](../phase-7-charge-itself.md#what-the-chassis-needs), one on each side of the motion sensor. The online models in the table don't have them yet.

- **Brass:** one strip per side, about 65 x 18 mm, 0.5 mm thick, its ends cut to 12 mm. They fold into the body, so no screw head is in the way of the station's springs. The front lies flush in the pad, at y = -102.2 mm.
- **Wire:** an M3 x 6 screw and a ring terminal behind each pad, screwed into an insert. Use a plug in these wires, because the contacts lift off with the shell.
- **Inside:** there is room for the fuse holder in front of the battery and for the diode in open air behind the distance sensor. Neither has a mount yet, and the fuse holder's size is a guess. Keep the warm diode away from printed parts.
- **Cable:** its socket stays where it was, high at the back.

## Files

- `horned/project`, `hornless/project`: the design files. They are in Partdown, the format of the 3D model page.
- `source`: the scripts that write them. Change the scripts, not the design files. They need Python with numpy and scipy:

```
source/build.sh hornless hornless/project
```

The scripts write the parts and the assembly. The tests, saved views and drive simulation in `project` are edited by hand.
