# Deploying to Rusty

Deployment is one command that both the user and agents can run, from the project root:

```bash
engineering/deploy/deploy.sh
```

It ships [rusty-pi](../dev/rusti-pi/README.md) as a Docker container run by Docker Compose. All the code to deploy lives in [../dev](../dev).

> **On hold since 2026-12-24.** The Pi's SD card reports file system errors and the Pi has logged undervoltage, so there has been no successful deployment to Rusty yet. Check the power supply and repair or replace the card first.

## Requirements

- **Development machine:** Docker Desktop running, and key-based SSH access to `iman@rusty`.
- **Rusty:** 64-bit Raspberry Pi OS, and Docker with the compose plugin, usable by `iman` without `sudo`.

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
| `Docker with the compose plugin is not usable` | Install Docker on Rusty, or give `iman` access to it. |
| `reports file system errors` | Do not deploy. Repair or replace the SD card. |
| `does not run a 64-bit OS` | Install 64-bit Raspberry Pi OS. |
| `did not become healthy` | Read the logs printed below it. The previous release was put back, if there was one. |
| `port 8000 did not answer correctly from here` | The release runs on Rusty. Check the network between the two machines. |

To see what is running on Rusty:

```bash
ssh iman@rusty 'cd rusty-pi && docker compose ps && docker compose logs --tail 50'
```

## Files

- `deploy.sh`: runs on the development machine
- `remote-up.sh`: sent to Rusty by `deploy.sh`; starts the release and rolls back. Do not run it by hand.
