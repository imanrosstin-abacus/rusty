#!/usr/bin/env bash
# Copies the Groq key from this machine to Rusty, or replaces it there. The key is never shown. See deploy.md.
#   set-groq-key.sh        copies ~/.config/rusty/env
#   set-groq-key.sh new    asks for a new key first, and saves it on this machine
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
FILE="$HOME/.config/rusty/env"

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
on_pi() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" "$@"; }

# Asks Groq about the key in a file, and prints only the status of the answer. The key goes in through a pipe, so it is
# in no list of processes
CHECK='check() { sed -n "s/^GROQ_API_KEY=/Authorization: Bearer /p" "$1" |
  curl -sS -o /dev/null -w "%{http_code}" --max-time 20 -H @- https://api.groq.com/openai/v1/models; }'
eval "$CHECK"

case "${1:-}" in
  "") ;;
  new)
    read -rsp "Paste the new key and press Enter. It stays invisible: " key
    echo
    case "$key" in gsk_*) ;; *) die "a Groq key begins with gsk_. Nothing was changed" ;; esac
    trap 'rm -f "$FILE.new"' EXIT
    (umask 077; mkdir -p "$(dirname "$FILE")"; printf 'GROQ_API_KEY=%s\n' "$key" > "$FILE.new")
    unset key
    answer="$(check "$FILE.new")" || die "Groq can't be reached. Nothing was changed"
    [ "$answer" = 200 ] || die "Groq does not accept this key (answer $answer). Nothing was changed"
    mv "$FILE.new" "$FILE"
    ;;
  *) echo "usage: $0 [new]" >&2; exit 2 ;;
esac

[ "$(grep -c '^GROQ_API_KEY=gsk_' "$FILE" 2>/dev/null)" = 1 ] || die "no key in $FILE. Run: $0 new"
chmod 600 "$FILE"
on_pi true || die "cannot reach $HOST over ssh"

# Only the line with the key. The old file stays until Groq has accepted the new one from there
grep '^GROQ_API_KEY=' "$FILE" | on_pi "$CHECK"'
  umask 077
  mkdir -p ~/.config/rusty && cd ~/.config/rusty && cat > env.new || exit 1
  answer="$(check env.new)"
  if [ "$answer" != 200 ]; then rm -f env.new; echo "answer of Groq: ${answer:-none}" >&2; exit 1; fi
  mv env.new env' || die "Groq did not accept the key from Rusty. Rusty keeps what it had"
echo "Rusty has the key, only its owner can read it, and Groq accepts it."

# The voice program reads the key when it starts
if on_pi 'docker ps -q --filter name=rusty-voice | grep .' > /dev/null; then
  on_pi 'docker restart $(docker ps -q --filter name=rusty-voice) > /dev/null'
  echo "The voice program started again with it."
fi
