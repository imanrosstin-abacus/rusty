#!/usr/bin/env bash
# Install what the voice program needs, in this folder. Safe to run again.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

VOICES="en_US-lessac-medium en_US-ryan-medium en_GB-alan-medium"

python="$(command -v python3.12 || true)"
[ -n "$python" ] || { echo "ERROR: needs Python 3.12. On a Mac: brew install python@3.12" >&2; exit 1; }
[ -x .venv/bin/python ] || "$python" -m venv .venv
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements-dev.txt
# About 60 MB for each voice. Voices that are already here are kept.
# shellcheck disable=SC2086
.venv/bin/python -m piper_tts.download_voices --download-dir voices $VOICES
echo "Ready. Try: .venv/bin/python -m rusty_voice.say \"Hello, I am Rusty.\""
