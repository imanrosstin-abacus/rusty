"""Counts for each day what is sent to Groq and what it costs, and stops at a limit. Show it: python -m rusty_voice.usage

The numbers are in a file, so that a restart doesn't reset them.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import os
import threading
import time
from pathlib import Path

from .settings import BUDGET_FILE, read_setting

log = logging.getLogger("rusty.usage")

FILE = Path(os.getenv("RUSTY_USAGE", Path(__file__).parent.parent / "usage.json"))
DOLLARS_A_DAY = 1.0  # unless the setting GROQ_DOLLARS_A_DAY says otherwise. GROQ_REQUESTS_A_DAY has no limit by default

# US dollars, from groq.com/pricing on 2026-12-25. The free plan costs nothing, but is counted too
SPEECH_SECOND = 0.04 / 3600
SPEECH_MIN_S = 10  # shorter sound costs as much as this
TOKENS = {"openai/gpt-oss-20b": (0.17 / 1e6, 0.36 / 1e6),  # in, and out
          "openai/gpt-oss-120b": (0.33 / 1e6, 0.71 / 1e6)}  # from console.groq.com/docs/models on 2026-12-29
VOICE_CHARACTER = 22 / 1e6  # from console.groq.com on 2026-12-27

KINDS = ("hear", "think", "speak")  # the requests, one after another in every answer
EMPTY = {"conversations": 0, **dict.fromkeys(KINDS, 0), "dollars": 0.0}


class Usage:
    def __init__(self, file: Path = FILE, budget: Path = BUDGET_FILE):
        self._file = file
        self._budget = budget
        self._lock = threading.Lock()
        self._new = False

    def days(self) -> dict[str, dict]:
        """Raises nothing. A damaged file counts as empty, and stays next to the new one."""
        try:
            saved = json.loads(self._file.read_text())
            if "day" in saved:  # from before 2026-12-28: only one day, without the kinds
                saved = {saved["day"]: {"think": saved["requests"], "dollars": saved["dollars"]}}
            return {day: {name: type(zero)(numbers.get(name, zero)) for name, zero in EMPTY.items()}
                    for day, numbers in saved.items()}
        except FileNotFoundError:
            pass
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            log.warning("%s is damaged, so counting starts again: %r", self._file, e)
            self._file.replace(self._file.with_suffix(".damaged"))
        return {}

    def today(self) -> dict:
        return self.days().get(_day(), dict(EMPTY))

    def limits(self) -> tuple[float, float]:
        """Dollars and requests a day. A limit that can't be read is 0, so that a typing error never costs money."""
        return (self._limit("GROQ_DOLLARS_A_DAY", DOLLARS_A_DAY), self._limit("GROQ_REQUESTS_A_DAY", math.inf))

    def _limit(self, name: str, normal: float) -> float:
        try:
            text = read_setting(name, self._budget)
            limit = float(text) if text else normal
            if limit >= 0:
                return limit
        except (OSError, ValueError):
            pass
        log.warning("%s is not a number from 0, so nothing is sent to Groq", name)
        return 0

    def used_up(self) -> bool:
        today, (dollars, requests) = self.today(), self.limits()
        return today["dollars"] >= dollars or sum(today[kind] for kind in KINDS) >= requests

    def new_conversation(self) -> None:
        """It counts with its first request, so that a wake-up in which nobody speaks doesn't."""
        self._new = True

    def add_request(self, kind: str) -> None:
        """Before it is sent, because a request without an answer can cost something too."""
        self._add(**{kind: 1, "conversations": int(self._new)})
        self._new = False

    def add_speech(self, seconds: float) -> None:
        self._add(dollars=max(seconds, SPEECH_MIN_S) * SPEECH_SECOND)

    def add_tokens(self, tokens_in: int, tokens_out: int, model: str) -> None:
        price_in, price_out = TOKENS.get(model) or max(TOKENS.values())
        self._add(dollars=tokens_in * price_in + tokens_out * price_out)

    def add_voice(self, characters: int) -> None:
        self._add(dollars=characters * VOICE_CHARACTER)

    def _add(self, **more) -> None:
        with self._lock:
            days = self.days()
            today = days.setdefault(_day(), dict(EMPTY))
            for name, amount in more.items():
                today[name] += amount
            new = self._file.with_suffix(".new")
            new.write_text(json.dumps(days))
            new.replace(self._file)  # never leaves half a file


def _day() -> str:
    return time.strftime("%Y-%m-%d")


def table(usage: Usage, count: int) -> str:
    dollars, requests = usage.limits()
    lines = ["Day         Conversations  Requests  (hear, think, speak)   Dollars"]
    days = sorted(usage.days().items())[-count:]
    for day, n in days:
        kinds = [n[kind] for kind in KINDS]
        lines.append(f"{day}  {n['conversations']:13}  {sum(kinds):8}  {'({}, {}, {})'.format(*kinds):21}  {n['dollars']:8.3f}")
    if len(days) > 1:
        lines.append(f"{len(days)} days, together ${sum(n['dollars'] for _, n in days):.3f}")
    lines.append(f"Limit a day: ${dollars:g}" + (f", {requests:g} requests" if requests < math.inf else ", any number of requests"))
    if usage.used_up():
        lines.append("Today's limit is reached, so nothing more is sent to Groq until midnight.")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=7)
    print(table(Usage(), max(1, parser.parse_args().days)))


if __name__ == "__main__":
    main()
