# 10 Connect the ESP32 to Rusty

**Mission:** [Phase 1: Sense](../mission.md)

## Description

Move the ESP32 from the Mac to the Pi and deploy. The container has no access to USB devices yet. **Needs the new power supply from phase 0:** the Pi already logs undervoltage, and the ESP32 draws its power from it.

## Steps

1. Check that the power supply is installed and that `vcgencmd get_throttled` returns `0x0`. If not, set this task to `blocked`.
2. Ask the user to plug the ESP32 into the Pi.
3. Give the container access to the serial port in `compose.yaml`, without running it as root or privileged. It must start without the ESP32 and find it again after replugging: a plain `devices:` entry does neither.
4. Deploy with `engineering/deploy/deploy.sh`.
5. Update [deploy.md](../../../engineering/deploy/deploy.md) and the [rusty-pi README](../../../engineering/dev/rusti-pi/README.md).

## Done when

- [ ] `/surroundings` on Rusty shows live values
- [ ] `deploy.sh --local` still works without an ESP32

## Test

1. `curl -fsS http://rusty:8000/surroundings`: real values, and the correct local time.
2. Unplug the ESP32 from the Pi and plug it back in: values become `unknown` within 60 seconds, then return without a restart.
3. Restart the Pi with the ESP32 unplugged: `/health` answers. Plug it in: values arrive.
4. `vcgencmd get_throttled` an hour later: still `0x0`.

## Diary

**2026-12-25**
- Blocked: the new power supply was ordered on 2026-12-24 and has not arrived yet.

**2026-12-27**
- Started before the new power supply is here, because the user asked to connect the ESP32 now. The Amazon supply holds so far, but the voltage dropped when a microphone was plugged into the running Pi. So the ESP32 goes in while the Pi is off. If the voltage drops with both, the ESP32 comes out again.
- The container sees the folder of all devices, but may only open USB serial ports. So it starts without the ESP32, and finds it later under any number.
- Installed at 11:08, and the ESP32 connected while the Pi was off. `/surroundings` on Rusty: 23 °C, 35 % humidity, `dark`, movement 1 second ago, and the correct local time. Test 1: pass.
- **The voltage dropped for 2 seconds during the start**, 16 seconds after power-on, with the ESP32 and the fifine microphone connected. The fifine starts with its large light on. Both or one of them can be the cause. So test 4 fails on the Amazon supply. The PiShop supply, or a USB hub with its own power, comes first.
- Not run yet: tests 2 and 3, because each plug and restart risks another drop.
