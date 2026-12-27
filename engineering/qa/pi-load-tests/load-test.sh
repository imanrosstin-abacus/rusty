#!/usr/bin/env bash
# Load test of Rusty's Pi. Runs from the development machine, over SSH, and takes about 13 minutes.
# 60 s full load on 4 cores, 30 s rest, then 10 minutes of 5 s load / 5 s idle.
# Stops early on low voltage, an SD card error, 84 °C or unreadable sensors. Saves nothing on the Pi.
set -uo pipefail
ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=10 -o ServerAliveCountMax=3 "${RUSTY_HOST:-iman@rusty}" 'bash -s' <<'EOF'
flags(){ vcgencmd get_throttled | cut -d= -f2; }
temp(){ vcgencmd measure_temp | tr -dc '0-9.'; }
clk(){ echo $(( $(vcgencmd measure_clock arm | cut -d= -f2) / 1000000 )); }
uv(){ dmesg | grep -ci 'undervoltage detected'; }
sd(){ dmesg | grep -ciE 'I/O error|EXT4-fs (error|warning)|mmc[^ ]*:.*(error|timeout|timed out)'; }
now(){ local t=${EPOCHREALTIME//[!0-9]/}; echo $((t / 1000)); }
at(){ local d=$(( T0 + $1 - $(now) )); if [ $d -gt 0 ]; then sleep "$(printf '%d.%03d' $((d/1000)) $((d%1000)))"; fi; }
PIDS=""
stop(){ [ -n "$PIDS" ] && kill $PIDS 2>/dev/null; }
burst(){ PIDS=""; for i in 1 2 3 4; do timeout "$1" sha256sum /dev/zero </dev/null >/dev/null 2>&1 & PIDS="$PIDS $!"; done; }
endburst(){ [ -n "$PIDS" ] && wait $PIDS 2>/dev/null; PIDS=""; }
trap stop EXIT; trap 'exit 1' HUP INT TERM PIPE

LIVE=0; MAXT=0; WHY=""
# sample <part> <load|idle>
sample(){
  local e=$(( ($(now) - T0) / 1000 )) F T C R=""
  F=$(flags); T=$(temp); C=$(clk)
  if [ -z "$F" ] || [ -z "$T" ]; then R=" cannot-read-sensors"
  else
    LIVE=$((LIVE | (F & 15))); MAXT=$(printf '%s\n%s\n' "$MAXT" "$T" | sort -n | tail -1)
    [ $((F & 1)) -ne 0 ] && R="$R live-undervoltage"; [ "$(uv)" -gt "$U0" ] && R="$R new-undervoltage-line"
    [ "$(sd)" -gt "$S0" ] && R="$R sd-error"; [ "${T%.*}" -ge 84 ] && R="$R temp"
  fi
  echo "$1 $2 t=${e}s flags=$F temp=$T clock=${C}MHz"
  if [ -n "$R" ]; then WHY="STOPPED at ${e}s:$R"; stop; return 1; fi
}
run(){
  local k b
  burst 60
  for k in 5 10 15 20 25 30 35 40 45 50 55 58; do at $((k*1000)); sample A load || return; done
  at 60500; endburst
  for k in 65 70 75 80 85 88; do at $((k*1000)); sample B idle || return; done
  for ((k=0; k<60; k++)); do
    b=$((90000 + k*10000))
    at $b; burst 5
    at $((b+2500)); sample C load || return
    at $((b+4400)); sample C load || return
    at $((b+5500)); endburst
    at $((b+7500)); sample C idle || return
    at $((b+9300)); sample C idle || return
  done
}

F=$(flags); U0=$(uv); S0=$(sd); T=$(temp)
echo "BASELINE $(date +%T) booted=$(uptime -s) flags=$F temp=$T clock=$(clk)MHz undervoltage=$U0 sd_errors=$S0"
if [ -z "$F" ] || [ -z "$T" ] || [ $((F & 1)) -ne 0 ] || [ "${T%.*}" -ge 60 ]; then
  echo "NOT STARTED: low voltage right now, 60 °C or warmer, or sensors not readable"; exit 2
fi
T0=$(now); run; endburst
echo "RESULT: ${WHY:-ran to the end} max_temp=$MAXT live_flags_seen=$(printf '0x%x' $LIVE)"
sleep 60
echo "FINAL $(date +%T) flags=$(flags) temp=$(temp) clock=$(clk)MHz undervoltage=$(uv) sd_errors=$(sd)"
[ -z "$WHY" ]
EOF
