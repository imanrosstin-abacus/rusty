# Phase 0: Healthy Pi

**Goal:** the Pi runs for a day without undervoltage or file system errors, and rusty-pi is deployed.

## What we measured (2026-12-24, before the new card)

| Item | Value |
| --- | --- |
| Memory | 904 MB, 302 MB used before rusty-pi |
| Disk | 31 GB, 6 GB used |
| Kernel log | `EXT4-fs error ... Directory block failed checksum`, `Undervoltage detected!` |
| `vcgencmd get_throttled` | `0x50000`: undervoltage and throttling have happened since start |

## What we measured (2026-12-26, on the GeeekPi supply)

GeeekPi 5 V 3.6 A supply with its USB-C to micro USB adapter. The Pi has heat sinks on both hot chips.

| Test | Highest | Slowest under load (normal is 1200 MHz) | Result |
| --- | --- | --- | --- |
| Startup | | | Two voltage drops, 15 and 29 seconds after power-on, about 4 seconds each. Flags `0x50000` |
| Full load without a break, lid on | 84.4 °C | 818 MHz | Stopped after 3 of 10 minutes because of heat |
| Full load without a break, lid off | 84.4 °C | 765 MHz | Stopped after 6 of 10 minutes because of heat |
| The new load test, lid off | 81.1 °C | 1087 MHz | Ran to the end. Slightly slower in 5 of 132 readings, and still warming slowly |

No new voltage drops in any load test, and no SD card errors. On 2026-12-27 two startups with nothing on USB were clean, but the voltage dropped when a USB microphone was plugged in, and at the startup with the microphone and the ESP32. So the supply has little to spare, and heat is a second problem: the Pi slows down from 80 °C, which also sets the flags.

**The full day passed on 2026-12-28:** 26 hours with the EarPods, the ESP32 and the display connected, flags `0x0`, no voltage drops and no SD card errors. That was after `cloud-init` and the desktop were turned off, and without the load test. On 2026-12-29 the PiShop.ca supply replaced it: no drops in the first 34 minutes, also while a USB speaker and microphone were plugged in. The user dropped a second full day on it. The load test is still open because of heat, until the fan is fitted.

Method, chart and readings: [load tests on the Pi](../engineering/qa/pi-load-tests/README.md).

## Calculations

- The Pi reports undervoltage below about 4.63 V. From 5.0 V that leaves 0.37 V to lose in the cable and connectors.
- At the recommended 2.5 A, cable and connectors together may have at most **148 mΩ**. Thin micro USB cables can exceed that. A 5.1 V supply with a fixed cable adds margin.
- Sensor data adds about 2 MB a day, so a 32 GB card has plenty of space. The risk to the card is losing power while writing, not wear.

## Options

| | Option | For | Against |
| --- | --- | --- | --- |
| Card | Repair the file system and keep it | Free | We don't know whether the card or the power caused it |
| | **New 32 GB card (chosen)** | Removes one unknown | About $28 |
| | USB SSD | Sturdier | More weight and current from a Pi that already has power problems |
| Power | Keep the supply, change the cable | Cheapest | Leaves an unknown |
| | **5.1 V 2.5 A supply with fixed cable (chosen)** | Made for the Pi 3B | About $10; stays useful at the desk after the battery arrives in phase 3 |

## Design

- 64-bit Raspberry Pi OS, SSH with keys only, Docker with the compose plugin. The Lite version was planned, but the card has the version with a desktop (found 2026-12-27). It costs about 77 MB of memory and can be switched off, so there is no need to install again. A new card should get Lite.
- Batch SQLite writes, and keep Docker logs limited to 10 MB (already set in `compose.yaml`).
- rusty-pi reports undervoltage and temperature as telemetry, so that we notice a problem early.

- A small fan above the Pi, blowing down on the heat sinks: HighPi Pro, 30 x 30 x 7.7 mm, on the [wishlist](../logistics/wishlist.md). Red goes to pin 4 (5 V), black to pin 6 (ground) and blue to pin 8 (GPIO 14, on and off). The seller gives no current; a similar 30 mm fan takes up to 130 mA. In phase 3 the battery module also uses pins 2 and 4, the only 5 V pins, so the fan's red wire must share one of them.

## Compromise

We replace both parts at once. That fixes the Pi soonest, but we won't learn which one was at fault.

## Tests

1. After a restart, `vcgencmd get_throttled` still returns `0x0` after 24 hours, including the [load test](../engineering/qa/pi-load-tests/README.md): 1 minute of full load on 4 cores, 30 seconds of rest, then 10 minutes of 5 seconds on, 5 seconds off. Changed on 2026-12-26 from 10 minutes of full load without a break, which Rusty will hardly ever ask of the Pi.
2. `dmesg | grep EXT4-fs` shows no errors.
3. `engineering/deploy/deploy.sh` succeeds, and `/health` answers after a restart.

## Sources

[Raspberry Pi thermal white paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-010139-WP-1-Use-case-specific%20thermal%20performance%20of%20Raspberry%20Pi%20SBCs.pdf) (4.63 V), [HighPi Pro fan](https://thepihut.com/products/highpi-pro-5v-fan-software-controlled), [similar 30 mm fan](https://universal-solder.ca/brushless-fan-5v-dc-30x30x10-mm/), measurements on Rusty.
