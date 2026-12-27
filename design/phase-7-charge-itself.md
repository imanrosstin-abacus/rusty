# Phase 7: Charge itself

**Goal:** Rusty can also charge without a cable. First you park it on a station, later it goes there by itself. **The cable stays:** both ways work from this phase on (decided by the user, 2026-12-26).

**Status: first draft of 2026-12-26.** The user first asked for wireless coils, then chose metal contacts and liked the [sketch](#sketch). Until the station exists, [charge with the cable](phase-3-drive.md#how-to-charge).

## Specs

| Spec | Value | Reason |
| --- | --- | --- |
| Power into Rusty | 12.6 V, 2 A | What the battery module takes |
| Charging time | Under 4 h from empty, with Rusty on | About as long as it runs |
| Parking | Within 10 mm sideways | Printed guides do the rest |
| Station with no Rusty on it | No power on the contacts | A child is around |
| Base height | 3 mm, with sloped edges | Rusty climbs 5 mm at most |

## Calculation: power is the bottleneck

Rusty uses about 7.8 W just by being on. Anything weaker never fills the battery while Rusty is on.

| Source | Into the battery | Result with Rusty on |
| --- | --- | --- |
| Small Qi receiver, 5 V 0.5 A | about 2 W | Battery still runs empty |
| **A 12.6 V 2 A charger through contacts** | up to 2 A | Full in about 3.5 h |

**Full in one hour is out of reach with these parts.** The Samsung 30Q cells take at most 4 A, about 50 W, and even then need 70 minutes. With Rusty on, that is about 58 W. The battery module takes 2 A, about 25 W, so a stronger charger or station does not help unless the module is replaced too. Charging gently also makes the cells last longer.

## Options

| Option | For | Against |
| --- | --- | --- |
| **Metal contacts (chosen)** | Full charging power. Few parts, about $45 with a second charger. Tolerates a few millimetres | Visible metal. Contacts wear and need wiping |
| Qi, as for phones | Nothing exposed, certified chargers detect metal objects | The hobby receiver we found gives 2.5 W. Rusty needs three times that just to stay on |
| Coil kit, 12 V 3 A | Enough power on paper, nothing exposed | The one we found is retired. It needs a 24 V supply and one more converter, because 12 V does not fill a 12.6 V battery. It warns to keep metal away from the coil and mentions no detection of metal objects, so a coin or toy on it could get hot |

To the user both stations work the same way: Rusty drives on and charges. A stronger Qi receiver may exist. To switch to coils later, first find one that gives at least 20 W.

## Design

```
wall ─ 12.6 V charger ─ socket ─ 3 A fuse ─ switch pressed by Rusty ─ 2 spring contacts    (station)
                                                                              │ touch
      battery module, charging input ─┬─ cable socket with a built-in switch
                                      └─ (through that switch) ─ 3 A fuse ─ diode ─ 2 flat contacts    (Rusty)
```

- **The switch** closes only when Rusty stands on the base.
- **The diode** keeps battery voltage off Rusty's contacts, so that a key across them can't short the battery. It costs about 0.45 V: the cells stop near 4.05 V instead of 4.2 V, which gives a little less running time and is easier on the cells.
- First measure the module's charging input with the charger unplugged. If it shows 0 V, the diode may not be needed.
- The module may only balance its cells near full charge. Charge by cable now and then, and compare the three cell voltages.
- **Cable and station at once: the cable wins.** Rusty's cable socket has a built-in switch that opens when a plug goes in, and the station's wire runs through it. So plugging in the cable disconnects the station. Without this, two chargers could push up to 4 A into an input made for 2 A. The socket's switch must carry 2 A.
- **The station gets its own charger,** so that the one from the battery module stays free for the cable.
- **The cable socket stays reachable from outside,** also when Rusty is parked on the station.
- The fuses and holders come from the ordered pack.
- The springs slide a little along the flat contacts as they bend, which helps to keep them clean. Rusty can only park nose first, so plus and minus can't be swapped.
- Rusty's own weight on the base keeps the station from sliding away.

### Sketch

![Contacts on Rusty and on the station](mechanical/charging/contact-sketch.png)

A first idea, drawn on the hornless body. The positions are not tested, and the marker's pattern is a placeholder.

- **On Rusty:** two flat contacts, 18 x 30 mm, one on each side of the white motion sensor, on small raised pads. They are about 78 mm apart, so a coin can't touch both.
- **On the station:** two bowed brass springs. They give way by several millimetres, so Rusty doesn't have to stop at an exact spot.
- **The switch** sits above the springs. Rusty presses it with its nose in the last millimetres.
- **Guides** between the wheels centre Rusty as it drives in.

### Proposal for the contacts on Rusty

Not decided yet: [how the contacts could be built into both bodies](mechanical/charging/contacts-on-rusty/README.md), with a picture.

## Finding the station

1. Rusty drives to where it last saw the station. The map from phase 5 helps.
2. The camera finds a printed marker (AprilTag) on the station's back board. The camera looks slightly upward, so the marker sits about 16 cm above the floor.
3. Rusty lines up from 50 cm away and drives in at 0.05 m/s. Guides on the base centre it.
4. It stops when the battery module reports charging, or after 20 cm. If it isn't charging, it backs out and tries again, 3 times at most. Then it asks for help.

**One stop rule needs an exception.** The ESP32 stops 15 cm before anything in front, which includes the back board. Parking mode allows less, but only at 0.05 m/s, for at most 20 cm, and while the Pi sees the marker. The drop sensors stay active.

Rusty goes to charge when asked ("go charge"), or by itself at 30%. It does not drive while it charges, except to leave when asked.

## What the chassis needs

- Two raised pads at the front with flat contacts, as in the [sketch](#sketch). The front is the first choice, because the camera looks forward. Check that the pads don't block the drop sensors or the screws behind them.
- The cable socket stays where the models have it, high at the back, clear of the station.
- A way for two wires to the battery module, and room for a fuse holder and the diode, which gets warm (about 0.9 W).
- **Decide this before printing.** The [body](mechanical/bodies/README.md) has no place for contacts yet.

## Safety

- 12.6 V is not a shock hazard, but shorted metal and lithium-ion cells can burn. That is what the switch, fuses and diode are for.
- Contacts sit under or between printed guides, out of easy reach of small fingers.
- The charger and its cord go behind furniture, out of the child's reach.
- Station on a hard floor, nothing flammable next to it, with a working smoke alarm in the room.
- Stay nearby for the first 5 charges. Feel the contacts, diode and battery after 30 minutes: warm is fine, too hot to hold is not.

## Tests

1. Station without Rusty: 0 V on its contacts. Rusty off the station: 0 V on its contacts.
2. A coin across the station's contacts: nothing happens.
3. Park by hand 10 times: it charges every time.
4. Full charge with Rusty on: note the time, the temperature and the three cell voltages.
5. "Go charge" from 10 places in the room: 9 work without help.
6. On the station, plug in the cable: Rusty keeps charging, and no current flows through the contacts. Unplug it: the station takes over.
7. Block the station with a box: Rusty gives up and says so.

## Sources

[Samsung 30Q data sheet](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/samsung_5F00_30q_5F00_data_5F00_sheet.pdf), [UPS Module 3S](https://waveshare.com/wiki/UPS_Module_3S), [its charger](https://www.pishop.ca/product/uninterruptible-power-supply-module-supports-charging-and-power-output-at-the-same-time-3s-5v-5a-output/), [Qi receiver, 5 V 500 mA](https://www.adafruit.com/product/1901), [coil kit, 12 V 3 A](https://core-electronics.com.au/wireless-charging-module-12v-3a.html), [how other builders dock their robots](https://groups.google.com/g/hbrobotics/c/s7yVHEiOGow) (sliding brass contacts, power only when docked, AprilTag)
