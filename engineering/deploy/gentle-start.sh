#!/usr/bin/env bash
# Makes Rusty's start lighter, because its voltage dropped 14 to 16 seconds after the kernel's start. Runs on the Pi:
#   ssh iman@rusty 'sudo bash -s -- on' < engineering/deploy/gentle-start.sh
# "off" undoes all of it. Both take effect at the next restart.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "run this with sudo" >&2; exit 1; }

CONFIG=/boot/firmware/config.txt
UNITS=/etc/systemd/system
SLOW_S=180 # until all programs have loaded, also at half speed. deploy.sh waits for it

case "${1:-}" in
  on)
    # Measured on 2026-12-27: without this, the firmware holds full speed for the first minute, whatever Linux asks for
    if ! grep -q '^initial_turbo=' "$CONFIG"; then
      cp -n "$CONFIG" "$CONFIG.before-gentle-start"
      printf '\n[all]\n# For a gentle start, see gentle-start.sh\ninitial_turbo=0\n' >> "$CONFIG"
    fi
    cat > "$UNITS/half-speed.service" <<'UNIT'
[Unit]
Description=Half speed while Rusty starts
DefaultDependencies=no
Before=systemd-udev-trigger.service
[Service]
Type=oneshot
ExecStart=/bin/sh -c 'echo 600000 > /sys/devices/system/cpu/cpufreq/policy0/scaling_max_freq'
RemainAfterExit=yes
[Install]
WantedBy=sysinit.target
UNIT
    cat > "$UNITS/full-speed.service" <<'UNIT'
[Unit]
Description=Full speed after the start
[Service]
Type=oneshot
ExecStart=/bin/sh -c 'cd /sys/devices/system/cpu/cpufreq/policy0 && cat cpuinfo_max_freq > scaling_max_freq'
UNIT
    cat > "$UNITS/full-speed.timer" <<UNIT
[Unit]
Description=Full speed after the start
[Timer]
OnBootSec=$SLOW_S
AccuracySec=1s
[Install]
WantedBy=timers.target
UNIT
    systemctl daemon-reload
    systemctl enable half-speed.service full-speed.timer
    # The first-time setup is done, and its results are saved outside of it
    touch /etc/cloud/cloud-init.disabled
    # No desktop
    systemctl set-default multi-user.target
    ;;
  off)
    sed -i '/^# For a gentle start, see gentle-start.sh$/,/^initial_turbo=0$/d' "$CONFIG"
    systemctl disable half-speed.service full-speed.timer || true
    rm -f "$UNITS"/half-speed.service "$UNITS"/full-speed.service "$UNITS"/full-speed.timer
    systemctl daemon-reload
    rm -f /etc/cloud/cloud-init.disabled
    systemctl set-default graphical.target
    ;;
  *) echo "usage: gentle-start.sh on | off" >&2; exit 2 ;;
esac
sync
echo "Done. It takes effect at the next restart"
