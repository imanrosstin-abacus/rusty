#!/usr/bin/env bash
# Ship rusty-pi to Rusty, start it and check it. With "voice", the voice program. See deploy.md.
# The image has only the packages, so it is built and sent only when they change.
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
BUILD_CONTEXT="${BUILD_CONTEXT:-desktop-linux}"
APP="rusty-pi" # also the name of the image, and of the folder in the home directory on the Pi
CODE=(app)
REQUIREMENTS=requirements.txt
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../dev/rusti-pi" && pwd)"
if [ "${1:-}" = voice ]; then
  APP="rusty-voice"
  CODE=(rusty_voice wake-words voices/fixed)
  REQUIREMENTS=requirements-pi.txt
  APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../dev/voice" && pwd)"
fi
TAG="$(date +%Y%m%d-%H%M%S)"
PACKAGES="packages-$(cat "$APP_DIR/Dockerfile" "$APP_DIR/$REQUIREMENTS" | shasum -a 256 | cut -c 1-12)"
IMAGE="$APP:$PACKAGES"

say() { printf '\n==> %s\n' "$*"; }
die() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }
on_pi() { ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=15 "$HOST" "$@"; }
# Always name the context: the active one may be the Pi itself.
local_docker() { docker --context "$BUILD_CONTEXT" "$@"; }

check_health() { # url: wait for the endpoint to report this version
  local body="" i
  for i in 1 2 3 4 5 6 7 8 9 10; do
    body="$(curl -fsS --max-time 5 "$1" 2>/dev/null)" || body=""
    case "$body" in *"\"version\":\"$TAG\""*) echo "$body"; return 0 ;; esac
    sleep 2
  done
  echo "last response: ${body:-none}" >&2
  return 1
}

build() { # platform
  say "Building $IMAGE for $1"
  local_docker buildx build --builder "$BUILD_CONTEXT" --platform "$1" \
    --tag "$IMAGE" --load "$APP_DIR"
}

deploy_local() {
  draw_eyes
  build "$(local_docker version --format '{{.Server.Os}}/{{.Server.Arch}}')"
  say "Starting on this machine"
  RUSTY_TAG="$TAG" RUSTY_IMAGE="$PACKAGES" local_docker compose -f "$APP_DIR/compose.yaml" up -d --wait --wait-timeout 120
  check_health "http://127.0.0.1:8000/health" || die "health check failed"
  say "Running locally: http://localhost:8000/health"
}

# The power supply is weak: the voltage dropped when the Pi worked at full speed.
MAX_FREQ=/sys/devices/system/cpu/cpufreq/policy0/scaling_max_freq
slow_down() {
  # At the end of its start, the Pi goes to full speed by itself (gentle-start.sh). Not in the middle of a copy
  on_pi 'while [ "$(cut -d . -f 1 /proc/uptime)" -lt 190 ]; do sleep 5; done'
  trap full_speed EXIT
  on_pi "echo 600000 | sudo -n tee $MAX_FREQ > /dev/null" || echo "WARNING: could not slow the Pi down" >&2
}
full_speed() {
  on_pi "sudo -n sh -c 'cat ${MAX_FREQ%/*}/cpuinfo_max_freq > $MAX_FREQ'" \
    || echo "WARNING: $HOST may still run at half speed. A restart undoes it" >&2
}
drops() { on_pi 'sudo -n dmesg | grep -ci "undervoltage detected" || true'; }

ship_code() {
  say "Sending the code"
  # COPYFILE_DISABLE and --no-xattrs keep the Mac's own extra files out
  COPYFILE_DISABLE=1 tar --no-xattrs --exclude __pycache__ --exclude .DS_Store -C "$APP_DIR" -czf - "${CODE[@]}" \
    | on_pi "mkdir -p $APP/releases/$TAG && tar -xzf - -C $APP/releases/$TAG && chmod -R a+rX $APP/releases/$TAG"
}

ship_image() { # platform
  if on_pi "docker image inspect $IMAGE > /dev/null 2>&1"; then
    say "The packages have not changed"
    return
  fi
  build "$1"
  say "Sending the packages to $HOST. This is large, and needed only when they change"
  local_docker save "$IMAGE" | gzip | on_pi 'gunzip | docker load'
}

# The pictures of the eyes are made here, because git doesn't keep them
draw_eyes() {
  [ "$APP" = rusty-pi ] || return 0
  local first="$APP_DIR/app/eyes/idle.eyes"
  if [ -f "$first" ] && [ -z "$(find "$APP_DIR/eyes" -name '*.py' -newer "$first")" ]; then return 0; fi
  say "Drawing Rusty's eyes"
  "$APP_DIR/.venv/bin/python" "$APP_DIR/eyes/build.py" || die "the eyes could not be drawn. Run engineering/qa/test.sh first, which installs what they need"
}

deploy_pi() {
  draw_eyes
  say "Checking $HOST"
  on_pi true || die "cannot reach $HOST over ssh. Is Rusty on and on this network?"
  on_pi 'docker compose version' || die "Docker with the compose plugin is not usable on $HOST"
  if on_pi 'dmesg 2>/dev/null | grep -q "EXT4-fs error"'; then
    die "the kernel on $HOST reports file system errors (see: dmesg | grep EXT4). Repair or replace the SD card first, more writes can make it worse"
  fi
  if on_pi 'dmesg 2>/dev/null | grep -qi "undervoltage detected"'; then
    echo "WARNING: $HOST reported undervoltage since it started, check its power supply" >&2
  fi
  local platform
  case "$(on_pi 'uname -m; getconf LONG_BIT' | tr '\n' ' ')" in
    "aarch64 64 ") platform=linux/arm64 ;;
    *) die "$HOST does not run a 64-bit OS. $APP needs 64-bit Raspberry Pi OS (some packages have no 32-bit ARM wheels)" ;;
  esac

  local before
  before="$(drops)"
  slow_down
  ship_image "$platform"
  ship_code
  [ "$(drops)" = "$before" ] || die "the voltage dropped during the copy. The old version still runs"
  on_pi "mkdir -p $APP && cat > $APP/compose.yaml.new" < "$APP_DIR/compose.yaml"

  say "Starting $TAG (rolls back if it does not become healthy)"
  on_pi "bash -s -- $APP $TAG $PACKAGES" < "$(dirname "${BASH_SOURCE[0]}")/remote-up.sh" \
    || die "deployment failed, see the output above"
  [ "$(drops)" = "$before" ] || echo "WARNING: the voltage dropped during the start" >&2

  if [ "$APP" = rusty-voice ]; then
    on_pi "cd $APP && docker compose logs --tail 5" # it opens no port, so its log shows what it does
    say "Deployed $TAG"
    return
  fi

  say "Checking health from this machine"
  local address
  address="$(ssh -G "$HOST" | awk '$1 == "hostname" { print $2; exit }')"
  check_health "http://$address:8000/health" \
    || die "$TAG is healthy on the Pi, but port 8000 did not answer correctly from here"
  say "Deployed $TAG: http://$address:8000/health"
}

case "${1:-}" in
  "") deploy_pi ;;
  voice)
    ls "$APP_DIR"/voices/fixed/*/*.wav > /dev/null 2>&1 \
      || die "the fixed sentences have no sound yet. In $APP_DIR, run: .venv/bin/python -m rusty_voice.fixed"
    # Docker would create the folder of the Groq key as root
    on_pi 'mkdir -p -m 700 ~/.config/rusty' || die "cannot reach $HOST over ssh. Is Rusty on and on this network?"
    deploy_pi
    ;;
  --local) deploy_local ;;
  *) echo "usage: $0 [voice | --local]" >&2; exit 2 ;;
esac
