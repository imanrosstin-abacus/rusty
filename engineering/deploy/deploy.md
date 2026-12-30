# Deploying to Rusty

> **Status, 2026-12-27:** rusty-pi runs on the Pi again. The voice program is a second container, which can fail or change without rusty-pi.

Deployment is one command that both the user and agents can run, from the project root:

```bash
engineering/deploy/deploy.sh
```

It ships [rusty-pi](../dev/rusti-pi/README.md) as a Docker container run by Docker Compose. **A normal update sends only our own code**, less than 4 MB. Python and the packages, several hundred MB, stay on Rusty until they change. All the code to deploy lives in [../dev](../dev).

## Requirements

- **Development machine:** key-based SSH access to `iman@rusty`. Docker Desktop must run only when the packages have changed, or for `--local`.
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
2. Slows Rusty's processor down to half speed until the end, because the power supply is weak.
3. If the `Dockerfile` or a `requirements` file has changed: builds the image with the packages on the development machine, because the Pi 3B has only 1 GB of memory, and sends it.
4. Sends the code to `~/rusty-pi/releases/<version>`, and `compose.yaml` to `~/rusty-pi`. The version is the time, such as `20261224-003721`. If the voltage dropped until here, it stops, and the old version keeps running.
5. Starts the new release and waits for it to become healthy. If it does not, the script prints its logs and puts the previous release back.
6. Deletes old code and images, keeping the current and the previous release.
7. Calls `/health` from the development machine and checks that the new version answers.

The command exits with 0 only if every step worked.

## Options

| Use | Command |
| --- | --- |
| Run on this machine instead of Rusty | `engineering/deploy/deploy.sh --local` |
| Deploy the [voice program](../dev/voice/README.md) instead of rusty-pi | `engineering/deploy/deploy.sh voice` |
| Use another SSH address | `RUSTY_HOST=iman@rusty.local engineering/deploy/deploy.sh` |
| Build with another Docker context (default `desktop-linux`) | `BUILD_CONTEXT=<name> engineering/deploy/deploy.sh` |

## The Groq key

The voice program needs a key from [console.groq.com](https://console.groq.com/keys). It lives in `~/.config/rusty/env`, on the development machine and on Rusty. Only the owner can read it there. It is never in git, in the image, in a log or in a chat.

| Use | Command |
| --- | --- |
| Copy the key to Rusty | `engineering/deploy/set-groq-key.sh` |
| **Replace the key**: create a new one, run this, and paste it | `engineering/deploy/set-groq-key.sh new` |

The script asks Groq whether the key works before it changes anything on Rusty, and restarts the voice program. **After replacing a key, delete the old one** on the page of Groq. Do that at once if a key was ever shown somewhere.

To keep keys out of git:

- `engineering/qa/check-secrets.sh` looks for keys in all files and in the history.
- `engineering/qa/check-secrets.sh install` checks every commit on this machine, and refuses one with a key. Run it once per machine.

## The PIN for driving

Rusty drives only for someone who knows the PIN. Run this to set it or to change it, and type 6 to 12 digits:

```bash
engineering/deploy/set-drive-pin.sh
```

It is saved in `~/.config/rusty/drive.env` on Rusty, where only the owner can read it, and nowhere else. rusty-pi starts again with it.

## What Groq costs, and its limit

Rusty counts its conversations and what it sends to Groq, for each day. At the limit it stops until midnight: it still wakes up, but only says that its budget for today is used up. Everything that doesn't need Groq goes on.

| What | Command |
| --- | --- |
| See the last 7 days, and the limits | `engineering/deploy/groq-budget.sh` |
| Allow at most $0.50 a day | `engineering/deploy/groq-budget.sh --dollars 0.50` |
| Allow at most 300 requests a day | `engineering/deploy/groq-budget.sh --requests 300` |
| Remove the limit of requests | `engineering/deploy/groq-budget.sh --requests none` |

- **The user chose $10 a day** on 2026-12-29. Without a setting, the limit is $1 a day, and any number of requests. With both limits, the first one that is reached counts.
- A change works at once, without a restart. It is saved in `~/.config/rusty/groq.env` on Rusty.
- **The free plan, which we left on 2026-12-29, has small limits:** [100 requests a day](https://console.groq.com/docs/rate-limits) for each model, and only 3,600 tokens of speech. About one request comes back every 14 minutes. When the language model `gpt-oss-20b` is used up, `gpt-oss-120b` answers, with 100 of its own. The live check on the Mac once used up a whole day. The paid plan allows at least 100,000 requests a day for each model.
- One answer takes at least 3 requests: to hear, to think and to speak.
- The dollars are our own calculation from Groq's price list, also on the free plan, where nothing is charged. The last request can go a little over the limit. Tests on the Mac are not included.
- **Groq has a monthly limit too, which is reached before ours: $5, with an email at $3** (set by the user on 2026-12-29, together with the paid plan). When it is reached, Rusty says that its budget for this month is used up, until the 1st or until the limit is raised. To change it, or for another account: set a [spend limit](https://console.groq.com/docs/spend-limits) at Groq. It covers everything that uses your account, but only counts whole months, and can be 10 to 15 minutes late.

## The volume

| What | Command |
| --- | --- |
| Set it to 60% | `engineering/deploy/volume.sh 60` |
| Set it now to what is saved, and show it | `engineering/deploy/volume.sh` |
| Go back to our default for the connected speaker, 75% for the one in Rusty | `engineering/deploy/volume.sh default` |

- A change works at once, without a restart. It is saved in `~/.config/rusty/sound.env` on Rusty, and stays when a new version is installed.
- Rusty sets it when it starts, and again at the start of each conversation. So it also comes back after the speaker was unplugged, or reset by a short fault on USB.

## The conversations

Rusty keeps what people say to it and what it answers, as text with times. It never keeps sound. They stay when a new version is installed. Every conversation is a session with its own number, from the wake word to the goodbye.

| What | Command |
| --- | --- |
| Read the last day with conversations | `engineering/deploy/conversations.sh` |
| Read the last 7 of these days | `engineering/deploy/conversations.sh --days 7` |
| List the sessions of the last 30 days, with their numbers | `engineering/deploy/conversations.sh --list` |
| Read one session | `engineering/deploy/conversations.sh --session 12` |
| Delete one session. It is shown first, and you confirm | `engineering/deploy/conversations.sh --delete 12` |
| Delete a day | `engineering/deploy/conversations.sh --delete 2026-12-28` |
| Delete all of them | `engineering/deploy/conversations.sh --delete all` |

- Only someone who can log in to Rusty can read them. They aren't on any page or in git. **Never copy them into the project folder.**
- Nothing deletes them by itself. A day of a lot of talking takes less than 100 KB.
- What Rusty says by itself, such as when it is picked up, belongs to no session. It goes only with its day.
- A number is never used twice, so a missing one was deleted.
- Rusty doesn't know who speaks, so it only says "Person". [Phase 6](../../design/phase-6-remember-people.md#sessions) links sessions to people. It also keeps words that weren't meant for it, when it wakes up by mistake.
- **A sign tells people that Rusty records.** The user puts one up wherever Rusty runs (decided on 2026-12-30). So Rusty never brings it up by itself, and only gives a short, true answer when someone asks.

## When it fails

| Message | What to do |
| --- | --- |
| `cannot reach iman@rusty over ssh` | Check that Rusty is on and on the same network. |
| `Docker with the compose plugin is not usable` | Run `install-docker.sh`, see [Setting up a fresh OS](#setting-up-a-fresh-os). |
| `reports file system errors` | Do not deploy. Repair or replace the SD card. |
| `does not run a 64-bit OS` | Install 64-bit Raspberry Pi OS. |
| `did not become healthy` | Read the logs printed below it. The previous release was put back, if there was one. |
| `the voltage dropped during the copy` | The old version still runs. Try again later, or with a better power supply. |
| `may still run at half speed` | Restart Rusty, or run the script again. |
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
- `gentle-start.sh`: runs on Rusty, once. Half speed for the first 3 minutes, and no desktop or first-time setup. `off` undoes it
- `deploy-esp32.sh`: runs on the development machine, for the ESP32
- `deploy.sh`: runs on the development machine
- `set-groq-key.sh`: copies the Groq key to Rusty, or replaces it
- `set-drive-pin.sh`: sets the PIN for driving
- `groq-budget.sh`: shows what Groq costs each day, and sets the limit
- `volume.sh`: sets how loud Rusty is
- `display-again.sh`: brings the eyes back when the display lost its picture
- `conversations.sh`: shows or deletes the conversations that Rusty keeps
- `remote-up.sh`: sent to Rusty by `deploy.sh`; starts the release and rolls back. Do not run it by hand.

## While the power supply is weak

**At startup** the voltage dropped in all three starts with USB devices on 2026-12-27, 14 to 20 seconds after the kernel's start, while sound, Wi-Fi, Bluetooth, the display and `cloud-init` were being set up. Since that evening the Pi has a gentler start:

```bash
ssh iman@rusty 'sudo bash -s -- on' < engineering/deploy/gentle-start.sh
```

It turns off `cloud-init` (the first-time setup of the OS) and the desktop, and keeps the processor at half speed for 3 minutes. `off` instead of `on` undoes it. The first start with it had no drop, and took 39 instead of 49 seconds. The firmware still held full speed in the first minute then, so `cloud-init` was the likely cause. Since then `initial_turbo=0` in `config.txt` prevents that; it has not been through a restart yet.

On the Amazon supply, the voltage dropped while an image was copied at full speed (2026-12-27). At half speed it held. So `deploy.sh` slows the Pi down by itself. Before other heavy work, or a restart of a container by hand, do it yourself:

```bash
ssh iman@rusty 'echo 600000 | sudo tee /sys/devices/system/cpu/cpufreq/policy0/scaling_max_freq'
```

Afterwards, do the same with `1200000`. A restart of the Pi undoes it too.
