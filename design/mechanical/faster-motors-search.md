# Faster motors: what the search found

For a **next robot**. On 2026-12-30 the user kept the servos for this one: motors, adapters and board would add about $100. A new robot gets faster motors from the start.

Listings were read on 2026-12-30, and nothing was bought or measured. Prices are in CA$, before tax. The motor speeds and sizes are from sellers' pages; the speeds of Rusty are calculated with 72 mm wheels.

## What to look for

- 12 V, 280 to 350 rpm, stall torque 1.5 kg·cm or more.
- 25 mm across, and at most 50 mm long without the shaft, so that two fit end to end in a body like this one.
- 4 mm shaft, 10 to 12 mm long, for [these 12 mm hex adapters](https://www.pololu.com/product/2684) (17 mm long, M4 wheel screws included).
- Brushless with a built-in driver, so that no driver board is needed.

## Motors

| Motor | Speed | Fits | Price each | Delivery | Verdict |
| --- | --- | --- | --- | --- | --- |
| [JGA25-2430, Amazon.ca](https://www.amazon.ca/dp/B0BDFTQ6TZ), brushless | 280 or 620 rpm at 12 V; 280 gives about 0.9 m/s | Yes, about 50 mm on paper | Not recorded | January 26 to February 16 | Right motor, too slow to arrive. Order early |
| [E-S Motor, RobotShop.ca](https://ca.robotshop.com/products/e-s-motor-dc-gearhead-brushless-motor-25mm-12v-300-rpm), brushless | 300 rpm, 1.0 m/s | Yes, 30.8 + 19 mm | $24.98 | Outside seller, date only at checkout | Best match if the date is fine |
| [DFRobot FIT0441, DigiKey](https://www.digikey.com/en/products/detail/dfrobot/FIT0441/6588579), brushless | 159 rpm, about 0.5 m/s | Yes: 25 mm across, shaft 4 x 12 mm. Length about 39 mm, not confirmed | $31.93, 459 in stock | Usually fast. $15 shipping under $100 | Quickest to get, but needs a 2 : 1 belt for 1 m/s |
| [Pololu 3251](https://www.pololu.com/product/3251), brushed | 280 rpm | Yes, 50 mm | $42.79 | One left at RobotShop.ca | Needs a driver board, and has no encoder |
| 25GA370 with encoder, brushed | Many | **No**, 65 to 70 mm | – | Common on Amazon | Needs a wider body and a driver board |

## Wiring notes for the JGA25-2430 type

From [a similar motor's page](https://precisionminidrives.com/product/25mm-brushless-planetary-gear-motor-model-nfp-gm25-bl2430). Test one motor before trusting them.

- Supply 8 to 15 V. Reversed polarity burns the motor.
- Speed (blue) and direction (yellow) count 2.0 V or more as high and 0.5 V or less as low, so 3.3 V from the ESP32 should do. **High or unconnected on the speed wire means stop.** PWM at 15 to 25 kHz.
- The pulse wire (green) is open collector: pull it up to 3.3 V, not to 5 V.
- Stall current up to 1.3 A each.
