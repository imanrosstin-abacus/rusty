#!/usr/bin/env bash
# Shows the conversations that Rusty keeps, or deletes them. See deploy.md.
#   conversations.sh                       the last day with conversations
#   conversations.sh --days 7              the last 7 of these days
#   conversations.sh --delete 2026-12-28   deletes a day, or all of them with "all"
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"

case "${1:-}" in
  "") [ $# = 0 ] ;;
  --days) [[ $# = 2 && "$2" =~ ^[0-9]{1,4}$ ]] ;;
  --delete) [[ $# = 2 && "$2" =~ ^([0-9]{4}-[0-9]{2}-[0-9]{2}|all)$ ]] ;;
  *) false ;;
esac || { sed -n '2,5s/^# *//p' "$0" >&2; exit 2; }

if [ "${1:-}" = --delete ]; then
  read -rp "This can't be undone. Type yes to delete $2: " answer
  [ "$answer" = yes ] || { echo "Nothing was deleted."; exit 1; }
fi
ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" \
  "cd rusty-voice && docker compose exec -T rusty-voice python -m rusty_voice.conversation_log $*" < /dev/null
