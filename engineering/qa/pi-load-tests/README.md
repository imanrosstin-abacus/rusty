# Load tests on the Pi

How we check that Rusty's Pi keeps its voltage, speed and temperature when it works hard.

## The test

Iman's design of 2026-12-26, with all 4 cores busy:

1. 60 seconds of full load
2. 30 seconds of rest
3. 10 minutes of 5 seconds full load, 5 seconds rest

It takes about 13 minutes. From the project root:

```bash
engineering/qa/pi-load-tests/load-test.sh
```

- **Load:** `sha256sum /dev/zero`, once per core. It is pure processor work and writes nothing to the SD card.
- **Readings:** temperature, clock speed, `vcgencmd get_throttled` and the kernel log, every few seconds.
- **It stops early** on low voltage, an SD card error, 84 °C, or when the sensors can't be read. It doesn't start above 60 °C.
- **Pass:** it runs to the end with `live_flags_seen=0x0`, so no low voltage and no slowdown. The Pi slows itself down from 80 °C.

Note whether the case lid is on, and which power supply is used.

## Results, 2026-12-26

Pi 3B with heat sinks on both hot chips, GeeekPi 5 V 3.6 A supply with its USB-C to micro USB adapter, nothing in the USB ports. rusty-pi was running.

| | 1. Non-stop, lid on | 2. Non-stop, lid off | 3. The test above, lid off |
| --- | --- | --- | --- |
| Planned load | 10 min | 10 min | 1 min, then bursts for 10 min |
| Ended | Stopped at 2 min 56 s, 84 °C limit | Stopped at 6 min 20 s, 84 °C limit | Ran to the end |
| Temperature at start | 46.7 °C | 49.9 °C | 49.9 °C |
| Reached 80 °C | About 1 min | 67 s | By about 9 min, in the saved readings |
| Highest | 84.4 °C | 84.4 °C | 81.1 °C |
| Lowest speed under load, normal is 1200 MHz | 818 MHz | 765 MHz | 1087 MHz |
| About 1 minute after | 62.8 °C | 62.8 °C | 61.2 °C |
| New voltage drops | 0 | 0 | 0 |
| SD card errors | 0 | 0 | 0 |
| rusty-pi | Healthy | Healthy | Healthy |
| Result | **Fail**, heat | **Fail**, heat | **Fail**, narrowly: slower in 5 of 132 readings under load |

![Temperature during the three tests](2026-12-26-temperature.png)

**What we learned**

- **Heat is the problem.** Taking the lid off helped only a little. In test 3 the average rose from 71.0 °C in the first 2 minutes of bursts to 77.4 °C in the last 2, and was still creeping up.
- **The supply holds under load.** Tests 1 and 2 prove less than they seem to, because a slowed-down Pi draws less power.
- **Startup is separate.** The load tests don't cover it, see [startups and USB devices](#startups-and-usb-devices).
- **Next:** repeat with the [fan](../../../logistics/wishlist.md), then with the lid on.

## Startups and USB devices

On the GeeekPi supply, except where the table says otherwise. The kernel log and the flags count from each startup. Times are from Toronto.

| When | Connected over USB | Voltage drops | Flags |
| --- | --- | --- | --- |
| Startup, 2026-12-26 21:41 | Nothing | 2, after 15 and 29 s, about 4 s each | `0x50000` |
| Startup, 2026-12-27 00:00, after the adapter was to be pushed in firmly | Nothing | 0 | `0x0` |
| Startup, 2026-12-27 09:38 | Nothing | 0 | `0x0` |
| Plugging in the fifine microphone while the Pi runs, 10:38 | fifine | 1, for 6 s | `0x50000` |
| 90 s with the microphone in use, its light off, 2 cores at full load, 10:48 | fifine | 0 | No live flag |
| Startup, 2026-12-27 11:15 | fifine with its light on, ESP32 | 1, after 16 s, for 2 s | `0x50000` |
| Startup, 2026-12-27 12:36 | fifine with its light on, ESP32, and the display on the pins | 1, after 16 s, for 4 s | `0x50000` |
| Copying and unpacking a new version, 12:47:02 | The same | 1, for 4 s | |
| Almost no load, just after that copy was stopped, 12:47:18 | The same | 1, for 4 s. Cause unknown | |
| The same copy with the processor at 600 MHz, 12:57 to 12:59 | The same, light off | 0 | No live flag |
| Normal use, 15:11 and 16:45 | The same | 2, while idle | |
| Startup, 2026-12-27 18:33 | EarPods instead of the fifine, ESP32, display | 1, after 16 s | |
| Restart of one container at full speed, 18:48 | The same | 1 | |
| Startup, 2026-12-27 21:23, with `cloud-init` and the desktop turned off | The same | 0 | `0x0` |
| **26 hours of running from that startup**, read 2026-12-28 23:40 | The same | **0** | **`0x0`** |
| **PiShop.ca supply:** startup, 2026-12-29 18:22 | ESP32 on the 15 cm cable, display | 0 | `0x0` |
| The same supply, plugging in the USB speaker and microphone while the Pi runs, melodies at up to 100 % volume, and a conversation. Read at 18:56 | ESP32, display, USB speaker, USB microphone | 0 | `0x0` |

- With nothing connected, the last two of the three startups were clean. A loose adapter probably caused the first two drops, but that isn't proven.
- With USB devices the supply has little to spare. We can't tell the ESP32 and the microphone's light apart as the cause of the drop at 11:15.
- With the display too, the voltage also dropped while the Pi was running. No file system or SD card errors followed, but low voltage during writing is a risk for the card. At 600 MHz the same copy caused no drop.
- **The full day passed on 2026-12-28:** 26 hours 17 minutes without a restart, no voltage drops and no SD card errors, at 58 °C when read. The deployments that day ran at 600 MHz, and the full load test was not part of it.
- The gentler start probably helped, but it is one startup only. On the GeeekPi supply, still plug USB devices in only while the Pi is off.
- **The PiShop.ca supply is better:** plugging in the speaker and the microphone caused no drop in 34 minutes of checks. A startup with both of them connected is not tested yet. The user dropped the second full day on 2026-12-29, because the first one passed and Rusty will run on its battery. The battery has [its own power test](../../../design/phase-3-drive.md#tests).

## About the data

- [2026-12-26-readings.csv](2026-12-26-readings.csv) holds the readings that were saved. More were taken but not kept: 27 of 34 in test 1, 60 of 73 in test 2 and 200 of 258 in test 3. The highest value of test 3 comes from the test's summary. `load-test.sh` now prints every reading.
- Test 3 ran an earlier version of `load-test.sh`, with the same load, timing and stop rules. The current version has been tried only with stand-in sensors, not yet on the Pi.
- Test 2 ran [load-test-nonstop.sh](load-test-nonstop.sh). Test 1 used the same load and stop rules, and printed less.
