# Body models

Two looks on the same chassis. Everything inside, the wheels and the face are identical, so either body fits the same parts.

| | [Horned](horned/) | [Hornless](hornless/) |
| --- | --- | --- |
| Picture | ![Horned](horned/horned.png) | ![Hornless](hornless/hornless.png) |
| 3D model | [Open](https://claude.ai/artifact/DKKEKtpFcTTuLdCnmfS3WH) | [Open](https://claude.ai/artifact/YPQX5z1Kpoec8fjwXbZvqY) |
| Microphone | Plugged into the Pi (2026-12-31). The ear at the foot of a horn is the fallback | Plugged into the Pi. The right ear pod is the fallback |
| Rear | Devil tail | Ducktail spoiler over the air vents |
| Widest part | The horns, 19 cm | The body, 18 cm |

**The user wants the horned one (2026-12-30).** Its version on the raised gear deck, with the real wheels, is in [servo gears](../servo-gears/README.md#model). The two models here still have the old wheels, without gears.

The model links are private to their owner.

Back to the [mechanical design](../README.md): screws, cooling, charging, printing and what to measure first.

## Files

- `horned/project`, `hornless/project`: the design files. They are in Partdown, the format of the 3D model page.
- `source`: the scripts that write them. Change the scripts, not the design files. They need Python with numpy and scipy:

```
source/build.sh hornless hornless/project
```

The scripts write the parts and the assembly. The tests, saved views and drive simulation in `project` are edited by hand.
