#!/usr/bin/env bash
# Build the ESP32 firmware, flash it over USB and check that it runs. See deploy.md.
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../dev/esp32" && pwd)"
PY="$APP_DIR/.venv/bin/python"

say() { printf '\n==> %s\n' "$*"; }
die() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

[ $# = 0 ] || { echo "usage: [ESP32_PORT=/dev/...] $0" >&2; exit 2; }

find_port() {
  if [ -n "${ESP32_PORT:-}" ]; then
    [ -e "$ESP32_PORT" ] || die "$ESP32_PORT does not exist"
    echo "$ESP32_PORT"; return
  fi
  local ports=() p
  for p in /dev/cu.usbserial* /dev/cu.SLAB_USBtoUART* /dev/cu.wchusbserial* /dev/cu.usbmodem* /dev/ttyUSB* /dev/ttyACM*; do
    if [ -e "$p" ]; then ports+=("$p"); fi
  done
  case ${#ports[@]} in
    0) die "no ESP32 found. Is it plugged in, with a cable that carries data?" ;;
    1) echo "${ports[0]}" ;;
    *) die "more than one USB serial port: ${ports[*]}. Choose one with ESP32_PORT=<port>" ;;
  esac
}

port="$(find_port)"
version="$(sed -n 's/.*FIRMWARE\[\] = "\(.*\)".*/\1/p' "$APP_DIR/src/main.cpp")"
[ -n "$version" ] || die "no FIRMWARE version found in src/main.cpp"

if ! "$PY" -c 'import platformio' 2>/dev/null; then
  say "Installing PlatformIO, once"
  python3 -m venv "$APP_DIR/.venv"
  "$PY" -m pip install -q --disable-pip-version-check -r "$APP_DIR/requirements.txt"
fi

say "Building and flashing firmware $version to $port"
"$PY" -W ignore -m platformio run -d "$APP_DIR" -t upload --upload-port "$port" \
  || die "building or flashing failed, see the output above"

say "Restarting the ESP32 and waiting for its start line"
"$PY" - "$port" "$version" <<'PYTHON' || die "the ESP32 did not report firmware $version"
import json, sys, time
import serial

port, version = sys.argv[1:]
s = serial.Serial(baudrate=115200, timeout=0.5)
s.port, s.dtr, s.rts = port, False, False
s.open()
s.rts = True  # holds the reset pin
time.sleep(0.1)
s.reset_input_buffer()
s.rts = False
end = time.time() + 10
while time.time() < end:
    line = s.readline().decode("utf-8", "replace").strip()
    try:
        message = json.loads(line)
    except ValueError:
        continue  # text from the boot loader
    if isinstance(message, dict) and message.get("type") == "start":
        print(line)
        sys.exit(message.get("firmware") != version)
sys.exit("no start line within 10 seconds")
PYTHON
say "Deployed firmware $version"
