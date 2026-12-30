# Wiring for the display

The [2.4-inch display](../../logistics/inventory.md) connects straight to the Pi. Connected on 2026-12-27 with [7 wires](#with-only-7-wires), and it works.

## Before you start

- The display's light takes extra power, and the Amazon supply has little to spare. We don't wait for the PiShop supply, but restart rarely until then. If the voltage drops during normal use, take the display off again.
- **Shut the Pi down and pull its plug.**
- You need 8 jumper wires with a socket at both ends, because the Pi and the display both have pins. With 7, see [below](#with-only-7-wires).
- Trust the labels on the back of the display, not their order.

## Wires

Pin 1 of the Pi is at the corner of the board, next to the SD card. Odd numbers are in the inner row, even numbers along the edge.

| Wire | Display | Pi pin | What it is |
| --- | --- | --- | --- |
| 1 | `VCC` | 17 | 3.3 V |
| 2 | `GND` | 20 | Ground |
| 3 | `CS` | 24 | GPIO 8, picks the display |
| 4 | `RESET` | 18 | GPIO 24 |
| 5 | `DC` | 22 | GPIO 25, command or picture |
| 6 | `SDI(MOSI)` | 19 | GPIO 10, the picture |
| 7 | `SCK` | 23 | GPIO 11, the clock |
| 8 | `LED` | 12 | GPIO 18, [switches the light](#the-light) |

- **Never use pin 2 or 4.** They carry 5 V. They and pins 6 and 9 are for the [battery module](drive.md#wires).
- `SDO(MISO)` and the five `T_` pins (touch) stay empty.
- The light stays off until rusty-pi shows the eyes.

## With only 7 wires

The eighth wire has a pin at one end. Its socket goes on **`RESET`** of the display, its pin into the **red `+` rail** of the ESP32's breadboard. The other 7 wires go as in the table.

- The red rail is 3.3 V, and the ESP32's USB cable connects its ground to the Pi's. **Never use the pink 5 V row.**
- The ESP32 must be connected to the Pi, or the display stays dark.
- `RESET` is the right one to move, because it only has to be high. The driver also resets the display with a command.

**Until 2026-12-28, `LED` had this wire,** so the light was always on. To change it:

1. Shut the Pi down, wait until its green light stops blinking, and **pull its plug.**
2. On the display, pull the socket off `LED` and the one off `RESET`. The other ends stay where they are, for now.
3. Push the socket that comes from the red rail on `RESET`.
4. Push the other one on `LED`, and move its far end on the Pi **from pin 18 to pin 12**. Pin 12 is in the same row, along the edge of the board, three pins closer to the SD card.
5. Check once more that nothing is on pins 2 and 4, then plug the Pi in. The screen lights up when the eyes appear, after about a minute.

## The light

After 20 minutes with closed eyes, rusty-pi makes the picture black and switches the light off. The picture alone is not enough, because the light behind it glows through black, and it is the part that wears.

**A pin of the Pi may switch it.** On the back of the board, `LED` leads through a resistor (R6) to a transistor (Q1), which switches the light. The current for the light comes from `VCC`. The [manual of a very similar board](https://www.lcdwiki.com/res/MSP2402/2.4inch_SPI_Module_MSP2402_User_Manual_EN.pdf) calls `LED` a control signal too. We have not measured its current.

## If the picture is gone, but the light is on

The display gets its setup only once, when its driver starts. If a wire or the flat cable behind the glass lets go for a moment, the screen stays evenly pale, although the Pi still sends the eyes. This happened twice on 2026-12-29: when the display was squeezed from the sides, and when it was moved into its test print. **Hold it by the edges of the red board.**

This starts the driver again, without restarting the Pi:

```
engineering/deploy/display-again.sh
```

If the screen is still pale, check the wires with the Pi off.

**Rusty can't notice this by itself,** because the display never answers: its `SDO(MISO)` isn't connected. Starting the driver now and then would make the eyes disappear for a moment and stop the sensors each time. So we do it by hand until the display sits firmly in the body.

## Settings on the Pi

In `/boot/firmware/config.txt`:

```
dtparam=spi=on
dtoverlay=fbtft,spi0-0,ili9341,bgr,reset_pin=24,dc_pin=25,rotate=90
```

In `/boot/firmware/cmdline.txt`, on the same line as the rest: `fbcon=map:1`. Without it, Linux writes its own text on the display.

- `ili9341` is the right chip for our display, although the board doesn't name it.
- If red and blue are swapped, remove `bgr`. If the picture is upside down, use `rotate=270`.
- The files from before are next to them, ending in `.before-display-2026-12-27`.
- Leave out `led_pin`, because rusty-pi switches the light itself.

Sources: [parameters of the driver](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/arch/arm/boot/dts/overlays/README), [text on displays](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/Documentation/fb/fbcon.rst).
