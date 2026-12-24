# Wishlist: what should we buy?

Parts needed for the agreed [plan](../plan/plan.md) and [design](../design/README.md).

- When the user asks to add something to the purchase list, add it here.
- Canadian sellers only.
- When the user says the order is placed, move the item to [ordered.md](./ordered.md).

## Items

Prices were checked on 2026-12-24, before tax and shipping. **est** marks our own estimate, not a shop's price.

### Phase 0: Healthy Pi

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Micro USB power supply, 5.1 V 2.5 A | 1 | $9.95 | [PiShop.ca](https://www.pishop.ca/product/micro-usb-power-supply-5-1v-2-5a-ul-listed-new-design/) |
| microSD card, 32 GB, A1, Lexar 633x | 1 | $16.99 | [Canada Computers](https://www.canadacomputers.com/en/microsd-cards/260169/lexar-high-performance-633x-32gb-microsdhc-uhs-i-u1-a1-v10-lsdmi32gbbnl633a.html) |

### Phase 1: Sense

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| 1 kΩ resistors, pack of 25 (two in series make 2 kΩ) | 1 | $1.95 | [PiShop.ca](https://www.pishop.ca/product/resistor-1k-ohm-16-watt-pth-pack-of-25/) |
| Female to female jumper wires, 20 cm, pack of 10 | 2 | $1.00 | Local maker store, in person |

### Phase 2: Talk

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Mini USB microphone | 1 | $8.95 | [PiShop.ca](https://www.pishop.ca/product/mini-usb-microphone/) |
| Mini USB speaker | 1 | $18.95 | [PiShop.ca](https://www.pishop.ca/product/mini-external-usb-stereo-speaker/) |

### Phase 3: Drive

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| MG996R servo, 360° continuous version | 2 | $11.99 | [Canada Robotix](https://www.canadarobotix.com/products/3055) |
| Battery module, Waveshare UPS Module 3S, with charger | 1 | $30.95 | [PiShop.ca](https://www.pishop.ca/product/uninterruptible-power-supply-module-supports-charging-and-power-output-at-the-same-time-3s-5v-5a-output/) |
| 18650 cell, 2600 mAh or more, known brand, flat top, under 67 mm long | 3 | ~$12 est | Battery shop |
| 5 V 3 A regulator (UBEC) for the servos | 1 | $14.94 | [PiShop.ca](https://www.pishop.ca/product/ubec-dcdc-step-down-buck-converter-5v-3a-output/) |
| LEGO wheels with tyres, 81.6 mm, pair | 1 | ~$12 est | Canadian LEGO parts seller, or your own LEGO |
| Swivel caster, 40 mm wheel | 1 | ~$6 est | Hardware store |
| PETG filament, 300 g, sold by the gram | 1 | $9.00 | Local maker store, in person |
| Hook-up wire, 5 ft, red and black | 2 | $1.60 | Local maker store, in person |
| M3 screws, nuts and threaded inserts | 1 | ~$5 est | Local maker store, in person, from $0.10 each |
| 3 A fuse with holder, switch for the servo power | 1 | ~$10 est | Hardware or electronic parts shop |

### Phase 4: Self-drive

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| SLAMTEC RPLIDAR C1 | 1 | $98.57 | [RobotShop Canada](https://ca.robotshop.com/products/slamtec-rplidar-c1-360-dtof-laser-scanner) |
| VL53L0X laser distance sensor, GY-530 board | 2 | $4.00 | Local maker store, in person |
| LSM6DSOX motion sensor, Adafruit | 1 | $18.95 | [PiShop.ca](https://www.pishop.ca/product/adafruit-lsm6dsox-6-dof-accelerometer-and-gyroscope-stemma-qt-qwiic/) |

### Phase 5: Be aware

| Item | Qty | Each | Where |
| --- | --- | --- | --- |
| Raspberry Pi Camera Module 3 Wide | 1 | $55.99 | [Canada Robotix](https://www.canadarobotix.com/products/3064) |

### Total

| Phase | Checked, CA$ | Estimated, CA$ |
| --- | --- | --- |
| Phase 0: Healthy Pi | 26.94 | – |
| Phase 1: Sense | 3.95 | – |
| Phase 2: Talk | 27.90 | – |
| Phase 3: Drive | 82.07 | 69.00 |
| Phase 4: Self-drive | 125.52 | – |
| Phase 5: Be aware | 55.99 | – |
| **All phases** | **322.37** | **69.00** |

## Buy only if needed

| Item | Price | Buy when |
| --- | --- | --- |
| 2x [EF90D 360° micro servo with wheel](https://www.pishop.ca/product/elecfreaks-360-digital-servo-with-wheel-and-tire-ef90d/), local pickup | $17.90 | You want to start at once. Plastic gears, and no published speed |
| 2x [70 mm servo wheel](https://www.canadarobotix.com/products/2523) | $5.98 | You don't want to print LEGO adapters. It is made for 25-tooth servos of MG995 size |
| [Raspberry Pi 5, 4 GB](https://www.pishop.ca/product/raspberry-pi-5-4gb/), and check the battery module can supply it | $156.85 | Vision or the map is too much for the Pi 3B in the phase 5 tests |
| [ReSpeaker XVF3800 4-microphone array](https://ca.robotshop.com/products/respeaker-xmos-xvf3800-w-case-ai-powered-4-mic-array-for-clear-voice-in-noise). Check stock: last seen as "re-stocking soon" | ~$90 est | The phase 2 tests show that Rusty can't hear you from 3 m |

## Before you buy

- Check what the two ESP32 starter kits contain. They probably include resistors and jumper wires.
- Buy phase by phase. Later choices depend on what the earlier tests show.
- PiShop.ca also sells 18650 cells ($12.95) and the camera ($50.95), but both were out of stock when checked.
- Buy 18650 cells only from a shop you trust. Fakes are common, and bad cells can catch fire.
