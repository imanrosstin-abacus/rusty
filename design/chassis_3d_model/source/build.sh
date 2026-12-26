#!/usr/bin/env bash
# Writes the design files of one body: build.sh horned|hornless FOLDER
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$2"
python3 "$here/gen.py" "$1" "$2"
python3 "$here/parts.py" "$1" "$2"
rm -f "$2/../pts.npy"
