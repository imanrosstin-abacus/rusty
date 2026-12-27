"""Chooses the microphone and the loudspeaker on the Pi. The Mac chooses its own.

A USB device wins over the ones that are built in. ALSA, the sound system of Linux, then converts the rate, and lets
the tone and the voice play at the same time.
"""

from __future__ import annotations

import re
from pathlib import Path

CARDS = Path("/proc/asound")
CONFIG = Path.home() / ".asoundrc"


def cards(folder: Path = CARDS) -> list[tuple[str, bool, bool, bool]]:
    """Name, whether it is a USB device, whether it records, and whether it plays."""
    file = folder / "cards"
    found = re.findall(r"^\s*(\d+) \[(\S+)\s*\]: (\S+)", file.read_text(), re.M) if file.exists() else []
    return [(name, kind == "USB-Audio", any(folder.glob(f"card{number}/pcm*c")), any(folder.glob(f"card{number}/pcm*p")))
            for number, name, kind in found]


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


def use_best() -> tuple[str | None, str | None]:
    """Looks again at what is plugged in. Call it while nothing plays or records."""
    chosen = choose(cards())
    CONFIG.write_text(config(*chosen))
    import sounddevice

    # Its list of devices is made once, so start it again. There is no public way
    sounddevice._terminate()
    sounddevice._initialize()
    return chosen
