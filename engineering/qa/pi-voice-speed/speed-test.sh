#!/usr/bin/env bash
# Measures how fast the voice program is on Rusty's Pi. Runs from the development machine, over SSH.
# About 5 minutes of work for the Pi. Stops at 78 °C, or when less than 80 MB of memory is free. It needs engineering/dev/voice/setup.sh to have run here.
#   speed-test.sh prepare   packs everything in build/, and does not touch the Pi
#   speed-test.sh           also copies it to the Pi (about 400 MB), runs it, and removes it again
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
VOICE=../../dev/voice
HOST="${RUSTY_HOST:-iman@rusty}"
FOLDER=voice-speed-test # in the home folder of the Pi

rm -rf build && mkdir -p build/deps
# The Pi needs ready-made packages for 64-bit ARM, as in the Dockerfile of rusty-pi
get() {
  "$VOICE/.venv/bin/python" -m pip install -q --disable-pip-version-check --no-compile --target build/deps \
    --only-binary=:all: --python-version 3.12 --implementation cp --platform "manylinux_2_28_${ARCH:-aarch64}" \
    --platform "manylinux_2_27_${ARCH:-aarch64}" --platform "manylinux_2_17_${ARCH:-aarch64}" \
    --platform "manylinux2014_${ARCH:-aarch64}" "$@"
}
get onnxruntime==1.23.2 piper-tts==1.9.2 httpx==0.28.1 scipy==1.18.1 scikit-learn tqdm requests
get --no-deps openwakeword==0.6.0 # it asks for tflite-runtime, which we don't use
MODELS=$("$VOICE/.venv/bin/python" -c 'import openwakeword, os; print(os.path.dirname(openwakeword.__file__))')/resources
cp -R "$MODELS" build/deps/openwakeword/
cp -R "$VOICE/rusty_voice" "$VOICE/wake-words" speed.py build/
mkdir build/voices && cp "$VOICE"/voices/en_US-hfc_female-medium* build/voices/
du -sh build
[ "${1:-}" = prepare ] && exit

remote() { ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=10 "$HOST" "$@"; }
flags() { remote 'date +%T; echo "$(vcgencmd get_throttled) $(vcgencmd measure_temp) undervoltage=$(dmesg | grep -ci "undervoltage detected")"; free -m | sed -n 2p; docker ps --format "{{.Names}} {{.Status}}"'; }
trap 'remote "docker rm -f voice-speed-test >/dev/null 2>&1; rm -rf ~/$FOLDER"' EXIT
flags
COPYFILE_DISABLE=1 tar -C build --no-xattrs -czf - . | remote "mkdir -p ~/$FOLDER && tar -C ~/$FOLDER -xzf -"
# The image of rusty-pi has the right Python. rusty-pi itself keeps running, and has priority: the kernel of the Pi
# has no memory limits, so if memory runs out, it ends this test first
remote "docker run --rm --name voice-speed-test --network none --read-only --tmpfs /tmp --oom-score-adj 1000 --cpu-shares 512 \
  -v ~/$FOLDER:/test:ro -w /test -e PYTHONPATH=/test:/test/deps -e PYTHONDONTWRITEBYTECODE=1 -e HOME=/tmp \
  \$(docker inspect -f '{{.Image}}' \$(docker ps -q --filter name=rusty-pi)) python speed.py" || true
flags
