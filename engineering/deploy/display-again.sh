#!/usr/bin/env bash
# Brings the eyes back when the display is lit but shows no picture. See design/wiring/display.md.
# The Pi stays on. rusty-pi stops for about 15 seconds, because it uses the display.
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" 'bash -s' <<'PI'
set -euo pipefail
driver=/sys/bus/spi/drivers/fb_ili9341
docker stop rusty-pi > /dev/null
trap 'docker start rusty-pi > /dev/null' EXIT  # also when something fails
if [ -e "$driver/spi0.0" ]; then echo spi0.0 | sudo tee "$driver/unbind" > /dev/null; sleep 2; fi
echo spi0.0 | sudo tee "$driver/bind" > /dev/null
PI
echo "The display has started again. The eyes appear in about 10 seconds. If the screen stays pale, a wire is loose."
