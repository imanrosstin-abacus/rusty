"""Counts what Groq would cost today, in a file, so that a restart does not reset it."""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

log = logging.getLogger("rusty.usage")

FILE = Path(os.getenv("RUSTY_USAGE", Path(__file__).parent.parent / "usage.json"))
MAX_DOLLARS_A_DAY = 1.0

# US dollars, from groq.com/pricing on 2026-12-25. The free plan costs nothing, but is counted too
SPEECH_SECOND = 0.04 / 3600
SPEECH_MIN_S = 10  # shorter sound costs as much as this
TOKEN_IN = 0.17 / 1e6
TOKEN_OUT = 0.36 / 1e6
VOICE_CHARACTER = 22 / 1e6  # from console.groq.com on 2026-12-27


class Usage:
    def __init__(self, file: Path = FILE, limit: float = MAX_DOLLARS_A_DAY):
        self._file = file
        self._limit = limit

    def today(self) -> dict:
        empty = {"day": time.strftime("%Y-%m-%d"), "requests": 0, "dollars": 0.0}
        try:
            saved = json.loads(self._file.read_text())
            if saved["day"] == empty["day"]:
                return {**empty, "requests": int(saved["requests"]), "dollars": float(saved["dollars"])}
        except FileNotFoundError:
            pass
        except (ValueError, KeyError, TypeError) as e:
            log.warning("%s is damaged, so counting starts again: %r", self._file, e)
        return empty

    def used_up(self) -> bool:
        return self.today()["dollars"] >= self._limit

    def add_speech(self, seconds: float) -> None:
        self._add(max(seconds, SPEECH_MIN_S) * SPEECH_SECOND)

    def add_tokens(self, tokens_in: int, tokens_out: int) -> None:
        self._add(tokens_in * TOKEN_IN + tokens_out * TOKEN_OUT)

    def add_voice(self, characters: int) -> None:
        self._add(characters * VOICE_CHARACTER)

    def _add(self, dollars: float) -> None:
        today = self.today()
        today["requests"] += 1
        today["dollars"] += dollars
        new = self._file.with_suffix(".new")
        new.write_text(json.dumps(today))
        new.replace(self._file)  # never leaves half a file
        log.info("today: %d requests, $%.5f", today["requests"], today["dollars"])
