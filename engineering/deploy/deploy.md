# Deploying to Rusty

Deployment is one command that both the user and agents can run, from the project root:

```bash
engineering/deploy/deploy.sh
```

It ships [rusty-pi](../dev/rusti-pi/README.md) as a Docker container run by Docker Compose. All the code to deploy lives in [../dev](../dev).

> **Status, 2026-12-24:** rusty-pi is deployed, but the Pi is unplugged because of low voltage. Do not deploy until its new power supply is installed.

## Requirements

- **Development machine:** Docker Desktop running, and key-based SSH access to `iman@rusty`.
- **Rusty:** 64-bit Raspberry Pi OS, and Docker with the compose plugin, usable by `iman` without `sudo`.

### Setting up a fresh OS

Do this once after installing the OS on a new card. The second command asks for the password of `iman` on Rusty.

```bash
scp engineering/deploy/install-docker.sh iman@rusty:
```

```bash
ssh -t iman@rusty 'sudo bash install-docker.sh'
```

A new OS also has new SSH keys, so SSH warns that the host identification has changed. If you just reinstalled the OS, remove the old key with `ssh-keygen -R rusty` and connect again.

## What it does

1. Checks that Rusty is reachable, runs a 64-bit OS and has Docker. It stops if the kernel log shows file system errors, and warns about undervoltage.
2. Builds the image on the development machine, because the Pi 3B has only 1 GB of memory. The tag is the build time, such as `20261224-003721`.
3. Sends the image and `compose.yaml` to Rusty over SSH. They go to Docker and `~/rusty-pi`.
4. Starts the new release and waits for it to become healthy. If it does not, the script prints its logs and puts the previous release back.
5. Deletes old images, keeping the current and the previous release.
6. Calls `/health` from the development machine and checks that the new version answers.

The command exits with 0 only if every step worked.

## Options

| Use | Command |
| --- | --- |
| Run on this machine instead of Rusty | `engineering/deploy/deploy.sh --local` |
| Use another SSH address | `RUSTY_HOST=iman@rusty.local engineering/deploy/deploy.sh` |
| Build with another Docker context (default `desktop-linux`) | `BUILD_CONTEXT=<name> engineering/deploy/deploy.sh` |

## When it fails

| Message | What to do |
| --- | --- |
| `cannot reach iman@rusty over ssh` | Check that Rusty is on and on the same network. |
| `Docker with the compose plugin is not usable` | Run `install-docker.sh`, see [Setting up a fresh OS](#setting-up-a-fresh-os). |
| `reports file system errors` | Do not deploy. Repair or replace the SD card. |
| `does not run a 64-bit OS` | Install 64-bit Raspberry Pi OS. |
| `did not become healthy` | Read the logs printed below it. The previous release was put back, if there was one. |
| `port 8000 did not answer correctly from here` | The release runs on Rusty. Check the network between the two machines. |

To see what is running on Rusty:

```bash
ssh iman@rusty 'cd rusty-pi && docker compose ps && docker compose logs --tail 50'
```

## Deploying to the ESP32

The [ESP32 firmware](../dev/esp32/README.md) has its own command. Connect the ESP32 to this machine over USB first:

```bash
engineering/deploy/deploy-esp32.sh
```

It finds the ESP32, builds the firmware, flashes it, restarts the ESP32 and checks that it reports the version it just got. The command exits with 0 only if every step worked. The first run also installs PlatformIO and the compiler, which can take 10 minutes.

- With more than one USB serial device, choose the ESP32: `ESP32_PORT=/dev/cu.usbserial-0001 engineering/deploy/deploy-esp32.sh`
- There is no rollback. If a new version does not work, check out the previous code and run the script again.
- `no ESP32 found` usually means a loose plug, or a cable that only charges.

## Files

- `install-docker.sh`: runs on Rusty, once per fresh OS
- `deploy-esp32.sh`: runs on the development machine, for the ESP32
- `deploy.sh`: runs on the development machine
- `remote-up.sh`: sent to Rusty by `deploy.sh`; starts the release and rolls back. Do not run it by hand.
