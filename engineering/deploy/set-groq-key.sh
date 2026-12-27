#!/usr/bin/env bash
# Copies the Groq key from this machine to Rusty, or replaces it there. The key is never shown. See deploy.md.
#   set-groq-key.sh        copies ~/.config/rusty/env
#   set-groq-key.sh new    asks for a new key first, and saves it on this machine
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
FILE="$HOME/.config/rusty/env"

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
on_pi() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" "$@"; }

# Prints only the status of Groq's answer. The key goes in through a pipe, so it is in no list of processes
CHECK='sed -n "s/^GROQ_API_KEY=/Authorization: Bearer /p" "$HOME/.config/rusty/env" |
  curl -sS -o /dev/null -w "%{http_code}" --max-time 20 -H @- https://api.groq.com/openai/v1/models'

case "${1:-}" in
  "") ;;
  new)
    read -rsp "Paste the new key and press Enter. It stays invisible: " key
    echo
    case "$key" in gsk_*) ;; *) die "a Groq key begins with gsk_. Nothing was changed" ;; esac
    (umask 077; mkdir -p "$(dirname "$FILE")"; printf 'GROQ_API_KEY=%s\n' "$key" > "$FILE.new"; mv "$FILE.new" "$FILE")
    unset key
    ;;
  *) echo "usage: $0 [new]" >&2; exit 2 ;;
esac

[ "$(grep -c '^GROQ_API_KEY=gsk_' "$FILE" 2>/dev/null)" = 1 ] || die "no key in $FILE. Run: $0 new"
chmod 600 "$FILE"
answer="$(bash -c "$CHECK")" || die "Groq can't be reached from this machine"
[ "$answer" = 200 ] || die "Groq does not accept the key (answer $answer), so Rusty keeps its old one"

on_pi 'umask 077 && mkdir -p ~/.config/rusty && cat > ~/.config/rusty/env.new && mv ~/.config/rusty/env.new ~/.config/rusty/env' \
  < "$FILE" || die "cannot reach $HOST over ssh"
answer="$(on_pi "$CHECK")" || die "the key is on Rusty, but Rusty can't reach Groq"
[ "$answer" = 200 ] || die "the key is on Rusty, but Groq answers $answer from there"
echo "Rusty has the key, only its owner can read it, and Groq accepts it."

# The voice program reads the key when it starts
if on_pi 'docker ps -q --filter name=rusty-voice | grep -q .'; then
  on_pi 'docker restart $(docker ps -q --filter name=rusty-voice) > /dev/null'
  echo "The voice program started again with it."
fi
