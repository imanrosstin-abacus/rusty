# Cooling

Rusty gets a small 5 V fan (decided by the user, 2026-12-27), because the Pi reached 84.4 °C under full load with its case open ([load tests](../../engineering/qa/pi-load-tests/README.md)). A closed body will be warmer.

- **Fan:** drawn for the [HighPi Pro](https://www.pishop.ca/product/highpi-pro-5v-cooling-fan/), 30 x 30 x 7.7 mm. A fan of another size needs a new mount.
- **Place:** above the Pi, blowing down on the heat sink.
- **Mount:** a printed bracket, screwed to the lidar mast. Its slots let it move 5 mm down or 3 mm up. As drawn, it is about 6 mm above a 6 mm heat sink. It takes screw holes 24 to 25 mm apart.
- **Order:** screw the bracket to the mast before the mast goes on the tray.
- **Air:** it comes in from below, around the wheels, and leaves through 8 slots at the back, about 800 mm² in all. That is more than the fan's own opening. Each slot is 4 mm high.
- **Wires:** the fan's are only 70 mm long. It hangs right beside pins 4 to 14. The battery module needs pins 2, 4, 6 and 9, so the fan's red wire shares pin 4 and its black wire goes on pin 14 ([wiring](../wiring/drive.md#wires)).
- **Not tested:** how warm the Pi gets in the closed body. Repeat the [load tests](../../engineering/qa/pi-load-tests/README.md) once the body is printed.
