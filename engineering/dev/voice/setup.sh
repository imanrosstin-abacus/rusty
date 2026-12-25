#!/usr/bin/env bash
# Install what the voice program needs, in this folder. Safe to run again.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

VOICE="en_US-hfc_female-medium"

if [ ! -x .venv/bin/python ]; then
  # A ready-made Python 3.12, only in this folder. Homebrew would have to compile it on an Intel Mac.
  python3 -m venv .tools
  .tools/bin/python -m pip install -q --disable-pip-version-check uv==0.14.0
  export UV_PYTHON_INSTALL_DIR="$PWD/.tools/python" UV_CACHE_DIR="$PWD/.tools/cache"
  .tools/bin/uv python install --no-bin 3.12
  .tools/bin/uv venv --managed-python --python 3.12 --seed .venv
fi
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements-dev.txt
# About 60 MB. It is kept if it is already here.
.venv/bin/python -m piper_tts.download_voices --download-dir voices "$VOICE"
# The models that tell speech from noise and hear the wake word, about 10 MB.
.venv/bin/python -c 'import openwakeword.utils as u; u.download_models(["hey_jarvis"])'
echo "Ready. Try: .venv/bin/python -m rusty_voice.say \"Hello, I am Rusty.\""
