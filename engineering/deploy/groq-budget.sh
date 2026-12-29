#!/usr/bin/env bash
# Shows what Rusty sent to Groq on each day, or sets how much is allowed. See deploy.md.
#   groq-budget.sh                               the last 7 days, and the limits
#   groq-budget.sh --days 30                     more days
#   groq-budget.sh --dollars 0.50                at most half a dollar a day. 0 sends nothing
#   groq-budget.sh --dollars 2 --requests 500    whichever comes first. "--requests none" removes that limit
set -euo pipefail

HOST="${RUSTY_HOST:-iman@rusty}"
FILE=.config/rusty/groq.env

usage() { sed -n '2,6s/^# *//p' "$0" >&2; exit 2; }
on_pi() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" "$@"; }

days=7 dollars="" requests=""
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || usage
  case "$1" in
    --days) [[ "$2" =~ ^[0-9]{1,4}$ ]] || usage; days="$2" ;;
    --dollars) [[ "$2" =~ ^[0-9]{1,4}(\.[0-9]{1,3})?$ ]] || usage; dollars="$2" ;;
    --requests) [[ "$2" =~ ^([0-9]{1,6}|none)$ ]] || usage; requests="$2" ;;
    *) usage ;;
  esac
  shift 2
done

# A limit that isn't named stays as it is
change() {
  [ -n "$2" ] || return 0
  on_pi "umask 077; mkdir -p .config/rusty; touch $FILE; { grep -v '^$1=' $FILE; [ '$2' = none ] || echo '$1=$2'; } > $FILE.new; mv $FILE.new $FILE" < /dev/null
}
change GROQ_DOLLARS_A_DAY "$dollars"
change GROQ_REQUESTS_A_DAY "$requests"
on_pi "cd rusty-voice && docker compose exec -T rusty-voice python -m rusty_voice.usage --days $days" < /dev/null
