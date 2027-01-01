# Build the soldered board

More: [cables to the sensors](board-cables.md), [reasons, later wires and sizes](board-notes.md).

![The solder side seen from below: 28 joints and 15 numbered wires](board/solder-side.svg)

**Reading a hole name:** A1 is letter A, number 01, as printed on the board. **Solder on the side that says "PY-5cmx7cm".** With A away from you, 1 is on the right there, as in the picture. Parts go on the other side.

**Every joint:** heat the leg and the ring together for 2 seconds, then add solder to them.

## Now: the ESP32 sockets

1. Push the two long sockets onto the **spare** ESP32. Their free holes go at the USB end.
2. Put the legs through the board from the top: one socket in A5 to T5, the other in A15 to T15. `3V3` is at A5, USB points to X.
3. Turn the board over. Solder **T5** and **T15** only. Check that both sockets sit flat.
4. **Pull the ESP32 out.** It stays out until the last part.
5. Solder **A5, E5, F5, I5, J5, L5, S5** and **A15, M15**. Nothing else.

Then you can cut the 15 green wires to the lengths in the table below, strip 3 mm at both ends, and number them with tape.

## When the plugs are here (January 2 or 4)

### The plug sockets

From the top, all openings facing the same way. Tape holds them while you solder.

| Plug | Legs in | Solder |
| --- | --- | --- |
| Light, 3 pins | B2 to D2 | All |
| Motors, 6 pins | K2 to P2 | K2, L2, O2, P2 |
| Movement, 5 pins | R2 to V2 | R2, S2, T2, V2 |
| Tilt, 3 pins | X4 to X6 | All |
| Temperature, 3 pins | X14 to X16 | All |

### The wires

On the solder side, flat on the board. Melt each end into its joint. All can be green.

| # | From | To | Cut to | What |
| --- | --- | --- | --- | --- |
| 1 | A15 | C2 | 50 mm | ground |
| 2 | C2 | L2 | 40 mm | ground |
| 3 | L2 | R2 | 30 mm | ground |
| 4 | R2 | X5 | 30 mm | ground |
| 5 | X5 | X15 | 40 mm | ground |
| 6 | A5 | B2 | 20 mm | 3.3 V |
| 7 | B2 | X4 | 75 mm | 3.3 V |
| 8 | X4 | X14 | 40 mm | 3.3 V |
| 9 | S5 | S2 | 20 mm | 5 V for movement |
| 10 | E5 | D2 | 20 mm | light |
| 11 | F5 | T2 | 55 mm | movement |
| 12 | I5 | O2 | 30 mm | left motor |
| 13 | J5 | P2 | 30 mm | right motor |
| 14 | L5 | X6 | 45 mm | tilt |
| 15 | M15 | X16 | 45 mm | temperature |

### Check before power

ESP32 out, no USB, multimeter on beep:

- **No beep:** C2 to B2, C2 to S2, B2 to S2, and between neighbouring joints that no wire connects.
- **Beep from C2:** L2, R2, X5, X15, A15.
- **Beep from B2:** X4, X14, A5.
- **Beep from end to end:** wires 9 to 15.

If one is wrong, don't connect power. Send the agent a photo of the solder side.

### Power on

1. Put the **spare** ESP32 in: `3V3` in A5, the free holes at the USB end. **One hole off can destroy it.**
2. Plug USB into the Mac, with no sensors connected. Unplug if anything gets hot or smells.
3. Measure from C2: 3.3 V at B2, X4 and X14, about 5 V at S2.

Next: the [cables to the sensors](board-cables.md), when the jumper wires are here (January 7 to 18).
