#!/usr/bin/env bash
# Runs on the Pi, sent over ssh by deploy.sh. Arguments: <app> <tag>. The app names the image and the folder
set -euo pipefail
app="$1"
cd "$HOME/$app"
tag="$2"

# Keep the running release so that it can be put back.
rm -f .env.prev compose.yaml.prev
if [ -f .env ] && [ -f compose.yaml ]; then
  cp .env .env.prev
  cp compose.yaml compose.yaml.prev
fi
mv compose.yaml.new compose.yaml
echo "RUSTY_TAG=$tag" > .env

# stdin is this script, so keep the commands away from it.
if ! docker compose up -d --wait --wait-timeout 180 < /dev/null; then
  echo "--- $tag did not become healthy, its last logs:" >&2
  docker compose logs --tail 40 < /dev/null >&2 || true
  if [ -f .env.prev ]; then
    mv .env.prev .env
    mv compose.yaml.prev compose.yaml
    echo "--- rolling back to $(cat .env)" >&2
    docker compose up -d --wait --wait-timeout 180 < /dev/null >&2 \
      || echo "--- ROLLBACK FAILED, $app is down" >&2
  else
    docker compose down < /dev/null >&2 || true
    rm -f .env
  fi
  docker image rm "$app:$tag" > /dev/null 2>&1 || true
  exit 1
fi

# Save SD card space: keep only this release and the previous one.
previous="$(sed -n 's/^RUSTY_TAG=//p' .env.prev 2>/dev/null || true)"
for old in $(docker image ls "$app" --format '{{.Tag}}'); do
  if [ "$old" != "$tag" ] && [ "$old" != "$previous" ]; then
    docker image rm "$app:$old" > /dev/null || true
  fi
done
