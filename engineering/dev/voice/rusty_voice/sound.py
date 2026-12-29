"""Chooses the microphone and the loudspeaker on the Pi. The Mac chooses its own.

A USB device wins over the ones that are built in. ALSA, the sound system of Linux, then converts the rate, and lets
the tone and the voice play at the same time.
"""

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

log = logging.getLogger("rusty.sound")

CARDS = Path("/sys/class/sound")  # Docker hides /proc/asound from containers
CONFIG = Path.home() / ".asoundrc"
VOLUME = os.getenv("RUSTY_VOLUME")  # percent. Without it, these
VOLUMES = {"Speaker": "40", "Headphone": "40", "PCM": "40", "Headset": "61"}  # Headset: Apple's EarPods, quiet at 40
CHOSEN = {"UACDemoV10": "65"}  # for one device, by its name in ALSA. This is the USB speaker in Rusty, chosen by the user


def cards(folder: Path = CARDS) -> list[tuple[str, bool, bool, bool]]:
    """Name, whether it is a USB device, whether it records, and whether it plays."""
    found = []
    for card in sorted(folder.glob("card[0-9]*")):
        number = card.name.removeprefix("card")
        found.append(((card / "id").read_text().strip(), "/usb" in str(card.resolve()),
                      any(folder.glob(f"pcmC{number}D*c")), any(folder.glob(f"pcmC{number}D*p"))))
    return found


def choose(found: list[tuple[str, bool, bool, bool]]) -> tuple[str | None, str | None]:
    """The names of the microphone and the loudspeaker. None if there is none."""
    usb_first = sorted(found, key=lambda card: not card[1])
    # Headphones before HDMI, which may have no screen
    speakers = sorted((card for card in usb_first if card[3]), key=lambda card: "hdmi" in card[0].lower())
    return next((card[0] for card in usb_first if card[2]), None), next((card[0] for card in speakers), None)


def config(microphone: str | None, speaker: str | None) -> str:
    sides = []
    if speaker:
        sides.append(f"""  playback.pcm {{
    type plug
    slave.pcm {{
      type dmix
      ipc_key 5678
      slave {{ pcm "hw:CARD={speaker}" rate 48000 period_size 960 buffer_size 7680 }}
    }}
  }}""")
    if microphone:
        sides.append(f'  capture.pcm "plughw:CARD={microphone}"')
    return "pcm.!default {\n  type asym\n" + "\n".join(sides) + "\n}\n"


def set_levels(microphone: str, speaker: str) -> None:
    """A new device can start silent. Its microphone must not be played on its own headphones."""
    wanted = [(speaker, name, f"{VOLUME or CHOSEN.get(speaker, usual)}%", "unmute") for name, usual in VOLUMES.items()]
    wanted.append((microphone, "Mic", "0%", "mute"))
    for card, name, level, switch in wanted:
        done = subprocess.run(["amixer", "-q", "-c", card, "sset", name, "playback", level, switch],
                              capture_output=True, text=True)
        if not done.returncode:  # most devices have only one of these
            log.info("%s of %s: %s", name, card, level)


def use_best() -> tuple[str | None, str | None]:
    """Looks again at what is plugged in. Call it while nothing plays or records."""
    chosen = choose(cards())
    CONFIG.write_text(config(*chosen))
    import sounddevice

    # Its list of devices is made once, so start it again. There is no public way
    sounddevice._terminate()
    sounddevice._initialize()
    return chosen
