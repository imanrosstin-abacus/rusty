"""Reads the settings in ~/.config/rusty, which are outside of git. They are read again each time, so a change works at once."""

from __future__ import annotations

import os
from pathlib import Path

KEY_FILE = Path(os.getenv("RUSTY_KEY_FILE", Path.home() / ".config" / "rusty" / "env"))
PIN_FILE = KEY_FILE.with_name("drive.env")  # engineering/deploy/set-drive-pin.sh writes it
VOLUME_FILE = KEY_FILE.with_name("sound.env")  # engineering/deploy/volume.sh writes it
BUDGET_FILE = KEY_FILE.with_name("groq.env")  # engineering/deploy/groq-budget.sh writes it


def read_setting(name: str, path: Path) -> str:
    """From the environment, or from a file with lines such as NAME=value. Empty when it is in neither."""
    value = os.getenv(name, "")
    if not value and path.exists():
        for line in path.read_text().splitlines():
            key, _, text = line.partition("=")
            if key.strip() == name:
                value = text.strip()
    return value
