#!/usr/bin/env bash
# Sets how loud Rusty is, at once and from now on. See deploy.md.
#   volume.sh            set it to what is saved, and show it
#   volume.sh 60         60 %
#   volume.sh default    what we chose for the connected speaker
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
FILE=.config/rusty/sound.env

usage() { sed -n '2,5s/^# *//p' "$0" >&2; exit 2; }
on_pi() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" "$@" < /dev/null; }

[ $# -le 1 ] || usage
case "${1:-}" in
  "") ;;
  default) on_pi "rm -f $FILE" ;;
  *)
    [[ "$1" =~ ^(100|[1-9]?[0-9])$ ]] || usage
    on_pi "umask 077; mkdir -p .config/rusty; echo RUSTY_VOLUME=$1 > $FILE.new; mv $FILE.new $FILE"
    ;;
esac
on_pi "cd rusty-voice && docker compose exec -T rusty-voice python -m rusty_voice.sound"
