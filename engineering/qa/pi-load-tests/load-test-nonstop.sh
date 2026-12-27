#!/usr/bin/env bash
# The earlier load test: up to 10 minutes of full load without a break. Kept as a record, as run on 2026-12-26 with the lid off.
# Use load-test.sh instead. Runs from the development machine; needs SSH access to iman@rusty.
ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=yes -o UpdateHostKeys=no -o ServerAliveInterval=10 -o ServerAliveCountMax=3 iman@rusty 'bash -s' 2>&1 <<'EOF'
up(){ cut -d. -f1 /proc/uptime; }
flags(){ vcgencmd get_throttled | cut -d= -f2; }
temp(){ vcgencmd measure_temp | tr -dc '0-9.'; }
clk(){ echo $(( $(vcgencmd measure_clock arm | cut -d= -f2) / 1000000 )); }
uv(){ dmesg | grep -ci 'undervoltage detected'; }
sd(){ dmesg | grep -ciE 'I/O error|EXT4-fs (error|warning)|mmc[^ ]*:.*(error|timeout|timed out)'; }
PIDS=""
stop(){ [ -n "$PIDS" ] && kill $PIDS 2>/dev/null; }
trap stop EXIT; trap 'exit 1' HUP INT TERM PIPE
F=$(flags); U0=$(uv); S0=$(sd); T=$(temp)
echo "BASELINE $(date +%T) booted=$(uptime -s) flags=$F temp=$T clock=$(clk)MHz undervoltage=$U0 sd_errors=$S0"
if [ -z "$F" ] || [ -z "$T" ] || [ $((F & 1)) -ne 0 ] || [ "${T%.*}" -ge 60 ]; then echo "NOT STARTED"; exit 2; fi
for i in 1 2 3 4; do timeout 600 sha256sum /dev/zero </dev/null >/dev/null 2>&1 & PIDS="$PIDS $!"; done
T0=$(up); echo "LOAD START $(date +%T) pids:$PIDS"
WHY="ran to the end"; MAXT=0; MINC=99999; N=0; SEEN=0; NEXT=60; SLOW=0; LIVE=0
while :; do
  sleep 5; A=0; for p in $PIDS; do kill -0 $p 2>/dev/null && A=$((A+1)); done
  E=$(( $(up) - T0 )); [ $A -eq 0 ] && break
  F=$(flags); T=$(temp); C=$(clk); U=$(uv); S=$(sd); N=$((N+1))
  if [ -z "$F" ] || [ -z "$T" ]; then WHY="STOPPED at ${E}s: cannot read sensors"; stop; break; fi
  SEEN=$((SEEN | F)); [ "$C" -lt "$MINC" ] && MINC=$C
  MAXT=$(printf '%s\n%s\n' "$MAXT" "$T" | sort -n | tail -1)
  while [ "${T%.*}" -ge $NEXT ]; do echo "** reached ${NEXT}C at ${E}s"; NEXT=$((NEXT+10)); done
  if [ "$C" -lt 1190 ]; then [ $SLOW -eq 0 ] && echo "** first clock below 1190MHz at ${E}s: ${C}MHz temp=$T"; SLOW=$((SLOW+1)); fi
  R=""; [ $((F & 1)) -ne 0 ] && R="$R live-undervoltage"; [ "$U" -gt "$U0" ] && R="$R new-undervoltage-line"
  [ "$S" -gt "$S0" ] && R="$R sd-error"; [ "${T%.*}" -ge 84 ] && R="$R temp"
  if [ $((N % 6)) -eq 1 ] || [ -n "$R" ]; then echo "t=${E}s flags=$F temp=$T clock=${C}MHz undervoltage=$U sd=$S alive=$A"; fi
  if [ -n "$R" ]; then WHY="STOPPED at ${E}s:$R"; stop; break; fi
done
sleep 2
echo "RESULT: $WHY (elapsed ${E}s) samples=$N slow_samples=$SLOW max_temp=$MAXT min_clock=${MINC}MHz flags_seen=$(printf '0x%x' $SEEN)"
LEFT=0; for p in $PIDS; do kill -0 $p 2>/dev/null && LEFT=$((LEFT+1)); done; echo "my load processes left: $LEFT; sha256sum running: $(pgrep -c -x sha256sum)"
PIDS=""
sleep 60
echo "FINAL $(date +%T) booted=$(uptime -s) flags=$(flags) temp=$(temp) clock=$(clk)MHz undervoltage=$(uv) sd_errors=$(sd)"
dmesg | grep -iE 'voltage|throttl'
docker inspect -f '{{.Name}} health={{.State.Health.Status}} restarts={{.RestartCount}}' rusty-pi-rusty-pi-1
EOF
echo "ssh exit: $?"; curl -fsS -m 10 http://rusty:8000/health
