#!/usr/bin/env bash
# Writes the design files of one body: build.sh horned|hornless FOLDER [contacts]
# "contacts" adds the draft contacts for the charging station, which are not decided yet
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$2"
python3 "$here/gen.py" "$@"
python3 "$here/parts.py" "$@"
rm -f "$2/../pts.npy"
