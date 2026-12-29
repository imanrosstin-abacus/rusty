# Python and the packages of the voice program. Its own code is not in here: compose.yaml mounts it, so that an
# update is small. Like rusty-pi, it is built on the development machine.
# The packages are fetched by a native pip, because pip for ARM under emulation takes very long.
FROM --platform=$BUILDPLATFORM python:3.12-slim AS deps
ARG TARGETARCH
RUN mkdir /data
COPY requirements-pi.txt .
RUN case "$TARGETARCH" in \
      arm64) arch=aarch64 ;; \
      amd64) arch=x86_64 ;; \
      *) echo "unsupported architecture: $TARGETARCH" >&2; exit 1 ;; \
    esac \
 && get() { pip install --no-cache-dir --no-compile --target /deps --only-binary=:all: \
      --python-version 3.12 --implementation cp \
      --platform "manylinux_2_28_$arch" --platform "manylinux_2_27_$arch" --platform "manylinux_2_17_$arch" \
      --platform "manylinux2014_$arch" "$@"; } \
 && get -r requirements-pi.txt \
 && get --no-deps openwakeword==0.6.0
# Compiled here once, otherwise the Pi compiles all of it again at every start. The files don't look at the clock
RUN python -m compileall -q -j 0 --invalidation-mode unchecked-hash /deps || true
# The models that its wake words build on, and the one that tells speech from noise
ADD --chmod=644 --checksum=sha256:70d164290c1d095d1d4ee149bc5e00543250a7316b59f31d056cff7bd3075c1f https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/embedding_model.onnx /models/
ADD --chmod=644 --checksum=sha256:ba2b0e0f8b7b875369a2c89cb13360ff53bac436f2895cced9f479fa65eb176f https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/melspectrogram.onnx /models/
ADD --chmod=644 --checksum=sha256:a35ebf52fd3ce5f1469b2a36158dba761bc47b973ea3382b3186ca15b1f5af28 https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/silero_vad.onnx /models/

FROM python:3.12-slim
# The only step that is emulated when building for the Pi. It takes about a minute
RUN apt-get update && apt-get install -y --no-install-recommends libportaudio2 alsa-utils && rm -rf /var/lib/apt/lists/*
# It writes only to /tmp and /data
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/deps HOME=/tmp RUSTY_USAGE=/data/usage.json RUSTY_KEY_FILE=/key/env
WORKDIR /srv
COPY --from=deps /deps /deps
COPY --from=deps /models /deps/openwakeword/resources/models
COPY --from=deps --chown=1000:1000 /data /data
USER 1000
CMD ["python", "-m", "rusty_voice.service"]
