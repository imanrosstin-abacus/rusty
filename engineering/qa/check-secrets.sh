#!/usr/bin/env bash
# Fails if something that looks like a key is in the files that git knows, or in its history. It shows where, never the key.
#   check-secrets.sh          everything, which takes some seconds
#   check-secrets.sh staged   only what the next commit adds
#   check-secrets.sh install  runs "staged" before every commit on this machine
set -euo pipefail
cd "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
KEYS='gsk_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[A-Za-z0-9_-]{30,}|AKIA[A-Z0-9]{16}|BEGIN [A-Z ]*PRIVATE KEY'

found() { printf 'ERROR: this looks like a key or a password:\n%s\n' "$1" >&2; exit 1; }

case "${1:-}" in
  staged)
    # Not grep -q: it stops early, and then the pipe counts as failed
    git diff --cached -U0 --text | grep -a '^+' | grep -aE "$KEYS" > /dev/null \
      && found "$(git diff --cached --name-only --text --pickaxe-regex -S"$KEYS")"
    ;;
  install)
    hook="$(git rev-parse --git-path hooks)/pre-commit"
    [ ! -e "$hook" ] || grep -q check-secrets "$hook" || { echo "ERROR: $hook exists already" >&2; exit 1; }
    printf '#!/bin/sh\nexec engineering/qa/check-secrets.sh staged\n' > "$hook"
    chmod +x "$hook"
    echo "Every commit is checked from now on"
    ;;
  "")
    files="$(git grep -laE "$KEYS" || true)"
    [ -z "$files" ] || found "$files"
    commits="$(git log --all --text --pickaxe-regex -S"$KEYS" --format='%h %s')"
    [ -z "$commits" ] || found "$commits"
    echo "No keys in the files or in the history"
    ;;
  *) echo "usage: $0 [staged | install]" >&2; exit 2 ;;
esac
exit 0
