#!/usr/bin/env bash
# Sets the PIN for driving Rusty, or replaces it. Without a PIN, nobody can drive. See deploy.md.
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
on_pi() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" "$@"; }

[ $# = 0 ] || { echo "usage: $0" >&2; exit 2; }
on_pi true || die "cannot reach $HOST over ssh"
read -rsp "Choose a PIN of 6 to 12 digits and press Enter. It stays invisible: " pin
echo
[[ "$pin" =~ ^[0-9]{6,12}$ ]] || die "that is not 6 to 12 digits. Nothing was changed"

printf 'DRIVE_PIN=%s\n' "$pin" | on_pi 'umask 077
  mkdir -p ~/.config/rusty && cd ~/.config/rusty && cat > drive.env.new && mv drive.env.new drive.env'
echo "Rusty has the PIN."

# The container gets it when it is made again
on_pi 'cd rusty-pi && docker compose up -d --wait --wait-timeout 180' < /dev/null \
  || die "rusty-pi did not start again. Look at its logs, see deploy.md"
echo "rusty-pi started again with it. Open control pages must ask for the new PIN."
