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
- **Startup is separate.** The voltage dropped twice, 15 and 29 seconds after power-on, for about 4 seconds each. The load tests don't cover that.
- **Next:** repeat with the [fan](../../../logistics/wishlist.md), then with the lid on.

**About the data**

- [2026-12-26-readings.csv](2026-12-26-readings.csv) holds the readings that were saved. More were taken but not kept: 27 of 34 in test 1, 60 of 73 in test 2 and 200 of 258 in test 3. The highest value of test 3 comes from the test's summary. `load-test.sh` now prints every reading.
- Test 3 ran an earlier version of `load-test.sh`, with the same load, timing and stop rules. The current version has been tried only with stand-in sensors, not yet on the Pi.
- Test 2 ran [load-test-nonstop.sh](load-test-nonstop.sh). Test 1 used the same load and stop rules, and printed less.
