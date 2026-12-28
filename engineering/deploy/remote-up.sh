#!/usr/bin/env bash
# Runs on the Pi, sent over ssh by deploy.sh. Arguments: <app> <tag> <image tag>.
# The app names the image and the folder. The code is already in releases/<tag>
set -euo pipefail
app="$1"
cd "$HOME/$app"
tag="$2"
image="$3"

# Keep the running release so that it can be put back.
rm -f .env.prev compose.yaml.prev
if [ -f .env ] && [ -f compose.yaml ]; then
  cp .env .env.prev
  cp compose.yaml compose.yaml.prev
fi
mv compose.yaml.new compose.yaml
printf 'RUSTY_TAG=%s\nRUSTY_IMAGE=%s\nRUSTY_CODE=./releases/%s\n' "$tag" "$image" "$tag" > .env

# stdin is this script, so keep the commands away from it.
if ! docker compose up -d --wait --wait-timeout 180 < /dev/null; then
  echo "--- $tag did not become healthy, its last logs:" >&2
  docker compose logs --tail 40 < /dev/null >&2 || true
  if [ -f .env.prev ]; then
    mv .env.prev .env
    mv compose.yaml.prev compose.yaml
    echo "--- rolling back to $(head -1 .env)" >&2
    docker compose up -d --wait --wait-timeout 180 < /dev/null >&2 \
      || echo "--- ROLLBACK FAILED, $app is down" >&2
  else
    docker compose down < /dev/null >&2 || true
    rm -f .env
  fi
  rm -rf "releases/$tag"
  exit 1
fi

# Save SD card space: keep only this release and the previous one.
of_previous() { sed -n "s/^$1=//p" .env.prev 2>/dev/null || true; }
previous="$(of_previous RUSTY_TAG)"
previous_image="$(of_previous RUSTY_IMAGE)"
for old in releases/*; do
  case "${old#releases/}" in "$tag" | "$previous") ;; *) rm -rf "$old" ;; esac
done
for old in $(docker image ls "$app" --format '{{.Tag}}'); do
  # Until 2026-12-27 every release had an image of its own, with the name of the release
  if [ "$old" != "$image" ] && [ "$old" != "${previous_image:-$previous}" ]; then
    docker image rm "$app:$old" > /dev/null || true
  fi
done
