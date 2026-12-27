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
| 8 | `LED` | 12 | GPIO 18, switches the light on |

- **Never use pin 2 or 4.** They carry 5 V. Pins 4 and 6 are for the fan.
- `SDO(MISO)` and the five `T_` pins (touch) stay empty.
- The light stays off until Linux has found the display, so it takes nothing in the first seconds of a start.

## With only 7 wires

Use the 7 wires for all but `LED`. For `LED`, use the last wire with a pin at one end: its socket goes on `LED`, its pin into the **red `+` rail** of the ESP32's breadboard.

- The red rail is 3.3 V, and the ESP32's USB cable connects its ground to the Pi's. **Never use the pink 5 V row.**
- The ESP32 must be connected to the Pi, or the display stays dark.
- The light is then always on, also during the start. In the settings below, leave out `led_pin=18`.
- `LED` is the right one to move, because it only has to be on. The other wires carry the picture or its power.

## Settings on the Pi

In `/boot/firmware/config.txt`:

```
dtparam=spi=on
dtoverlay=fbtft,spi0-0,ili9341,bgr,reset_pin=24,dc_pin=25,led_pin=18,rotate=90
```

In `/boot/firmware/cmdline.txt`, on the same line as the rest: `fbcon=map:1`. Without it, Linux writes its own text on the display.

- `ili9341` is the right chip for our display, although the board doesn't name it.
- If red and blue are swapped, remove `bgr`. If the picture is upside down, use `rotate=270`.
- The files from before are next to them, ending in `.before-display-2026-12-27`.
- After power-on, the screen is lit but empty for about a minute, until rusty-pi has started.

Sources: [parameters of the driver](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/arch/arm/boot/dts/overlays/README), [text on displays](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/Documentation/fb/fbcon.rst).
