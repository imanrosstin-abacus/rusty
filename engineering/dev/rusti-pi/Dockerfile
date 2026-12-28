# Python and the packages of rusty-pi. Its own code is not in here: compose.yaml mounts it, so that an update is small.
#
# Dependencies are fetched by a native pip, as prebuilt wheels for the target.
# Running pip for ARM under emulation takes about 10 minutes instead.
FROM --platform=$BUILDPLATFORM python:3.12-slim AS deps
ARG TARGETARCH
RUN mkdir /data
COPY requirements.txt .
RUN case "$TARGETARCH" in \
      arm64) arch=aarch64 ;; \
      amd64) arch=x86_64 ;; \
      *) echo "unsupported architecture: $TARGETARCH" >&2; exit 1 ;; \
    esac \
 && pip install --no-cache-dir --no-compile --target /deps --only-binary=:all: \
      --python-version 3.12 --implementation cp \
      --platform "manylinux_2_28_$arch" --platform "manylinux_2_17_$arch" \
      --platform "manylinux2014_$arch" \
      -r requirements.txt
# Compiled here once, otherwise the Pi compiles all of it again at every start. The files don't look at the clock
RUN python -m compileall -q -j 0 --invalidation-mode unchecked-hash /deps || true

# No RUN in this stage: it would be emulated when building for the Pi.
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/deps
WORKDIR /srv
COPY --from=deps /deps /deps
# A new volume takes over the owner of this folder, so that nobody can write to it.
COPY --from=deps --chown=nobody:nogroup /data /data
USER nobody
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--timeout-graceful-shutdown", "2"]
