#!/usr/bin/env bash
# Installs Docker and its compose plugin on Rusty, from Docker's own apt repository.
# Needed once per fresh OS. Runs on the Pi, as root. See deploy.md.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "run this with sudo" >&2; exit 1; }
user="${SUDO_USER:?run this with sudo from the account that deploys}"
. /etc/os-release
apt="apt-get -o DPkg::Lock::Timeout=300 -y"

$apt update
$apt install ca-certificates curl
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $VERSION_CODENAME stable" \
  > /etc/apt/sources.list.d/docker.list
$apt update
$apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Lets the deploy script use Docker without sudo. This gives the account root-level power.
usermod -aG docker "$user"
systemctl enable --now docker
sync
docker version --format 'Docker {{.Server.Version}} is running'
docker compose version
