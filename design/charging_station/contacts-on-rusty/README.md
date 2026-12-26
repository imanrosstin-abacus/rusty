# Proposal: metal contacts on Rusty

**Status: proposal, not decided.** The user asked on 2026-12-26 to save it here and will decide later. The plan and the [body models](../../chassis_3d_model/README.md) are unchanged. It is one way to give the body the contacts that [phase 7](../../phase-7-charge-itself.md) needs.

![Contacts on both bodies](contacts-on-rusty.png)

- **Brass:** one strip per side of the motion sensor, about 65 x 18 mm and 0.5 mm thick, its ends cut to 12 mm. They fold into the body, so no screw head is in the way of the station's springs. The front shows 18 x 32 mm, flush in the pad at y = -102.2 mm.
- **Wire:** behind each pad, an M3 x 6 screw in an insert holds the strip and a ring terminal. Use a plug in these wires, because the contacts lift off with the shell.
- **Inside:** there is room for the fuse holder in front of the battery, and for the diode in open air behind the distance sensor.

## Checked in the 3D model only

No parts bump into each other on either body, the shell lifts off, and the drop sensors' view stays clear.

## If it is chosen

1. Build the design files with the contacts:

   ```
   design/chassis_3d_model/source/build.sh horned design/chassis_3d_model/horned/project contacts
   design/chassis_3d_model/source/build.sh hornless design/chassis_3d_model/hornless/project contacts
   ```

2. Add mounts for the fuse holder and the diode. Measure the fuse holder first: its size is a guess. Keep the warm diode away from printed parts.
3. Correct the wishlist: 2 strips of about 18 x 65 mm, not 18 x 30 mm.
4. Do this before the body is printed, or it must be printed again.
