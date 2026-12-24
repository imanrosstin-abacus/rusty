# Phase 0: Healthy Pi

**Goal:** the Pi runs for a day without undervoltage or file system errors, and rusty-pi is deployed.

## What we measured (2026-12-24, before the new card)

| Item | Value |
| --- | --- |
| Memory | 904 MB, 302 MB used before rusty-pi |
| Disk | 31 GB, 6 GB used |
| Kernel log | `EXT4-fs error ... Directory block failed checksum`, `Undervoltage detected!` |
| `vcgencmd get_throttled` | `0x50000`: undervoltage and throttling have happened since start |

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

- 64-bit Raspberry Pi OS Lite, SSH with keys only, Docker with the compose plugin.
- Batch SQLite writes, and keep Docker logs limited to 10 MB (already set in `compose.yaml`).
- rusty-pi reports undervoltage and temperature as telemetry, so that we notice a problem early.

## Compromise

We replace both parts at once. That fixes the Pi soonest, but we won't learn which one was at fault.

## Tests

1. `vcgencmd get_throttled` returns `0x0` after 24 hours, including 10 minutes of full CPU load.
2. `dmesg | grep EXT4-fs` shows no errors.
3. `engineering/deploy/deploy.sh` succeeds, and `/health` answers after a restart.

## Sources

[Raspberry Pi thermal white paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-010139-WP-1-Use-case-specific%20thermal%20performance%20of%20Raspberry%20Pi%20SBCs.pdf) (4.63 V), measurements on Rusty.
