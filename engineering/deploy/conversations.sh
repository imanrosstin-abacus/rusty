#!/usr/bin/env bash
# Shows the conversations that Rusty keeps, or deletes them. See deploy.md. Every conversation is a session with a number.
#   conversations.sh                       the last day with conversations
#   conversations.sh --days 7              the last 7 of these days
#   conversations.sh --list                one line for each session of the last 30 days, with its number
#   conversations.sh --session 12          only this session
#   conversations.sh --delete 12           deletes this session
#   conversations.sh --delete 2026-12-28   deletes a day, or all of them with "all"
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"

on_rusty() {
  ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" \
    "cd rusty-voice && docker compose exec -T rusty-voice python -m rusty_voice.conversation_log $*" < /dev/null
}

case "${1:-}" in
  "") [ $# = 0 ] ;;
  --list) [ $# = 1 ] && set -- --list --days 30 ;;
  --days | --session) [[ $# = 2 && "$2" =~ ^[0-9]{1,6}$ ]] ;;
  --delete) [[ $# = 2 && "$2" =~ ^([0-9]{1,6}|[0-9]{4}-[0-9]{2}-[0-9]{2}|all)$ ]] ;;
  *) false ;;
esac || { sed -n '2,8s/^# *//p' "$0" >&2; exit 2; }

if [ "${1:-}" = --delete ]; then
  what="$2"
  if [[ "$2" =~ ^[0-9]+$ ]]; then
    on_rusty --session "$2" # so that you see what will be gone
    what="session $2"
  fi
  read -rp "This can't be undone. Type yes to delete $what: " answer
  [ "$answer" = yes ] || { echo "Nothing was deleted."; exit 1; }
fi
on_rusty "$@"
