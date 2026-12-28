"""Keeps the words of every conversation. Read them: python -m rusty_voice.conversation_log [--days 7]

One file a day, in the folder of the data that stays when a new version is installed. Only text, never sound. On Rusty,
engineering/deploy/conversations.sh reads and deletes them from another computer.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
from collections.abc import Callable, Iterator
from datetime import datetime, timedelta
from pathlib import Path

log = logging.getLogger("rusty.conversation_log")

FOLDER = Path(os.getenv("RUSTY_CONVERSATIONS", Path(__file__).parent.parent / "conversations"))
PERSON, RUSTY = "person", "rusty"


class ConversationLog:
    """It never raises, so that a full SD card doesn't make Rusty silent."""

    def __init__(self, folder: Path = FOLDER, clock: Callable[[], datetime] = lambda: datetime.now().astimezone()):
        self._folder = folder
        self._clock = clock

    def add(self, who: str, text: str) -> None:
        now = self._clock()
        line = json.dumps({"time": now.isoformat(timespec="seconds"), "who": who, "text": text}, ensure_ascii=False)
        try:
            self._folder.mkdir(mode=0o700, parents=True, exist_ok=True)
            file = os.open(self._folder / f"{now:%Y-%m-%d}.jsonl", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            with os.fdopen(file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError as e:
            log.warning("can't keep the conversation: %s", e)


def days(folder: Path = FOLDER) -> list[Path]:
    """The files, oldest first."""
    return sorted(file for file in folder.glob("*.jsonl") if re.fullmatch(r"\d{4}-\d\d-\d\d", file.stem))


def readable(file: Path) -> Iterator[str]:
    yield f"{datetime.strptime(file.stem, '%Y-%m-%d'):%A, %B %d, %Y}"
    before = None
    for line in file.read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(line)
            time, who, text = datetime.fromisoformat(entry["time"]), entry["who"], entry["text"]
        except (ValueError, KeyError, TypeError):
            continue  # half a line, when the power went off
        if before is None or time - before > timedelta(minutes=1):
            yield ""
        before = time
        yield f"{time:%H:%M:%S}  {'Rusty ' if who == RUSTY else 'Person'}  {text}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--days", type=int, default=1, help="how many of the last days with conversations to show")
    what.add_argument("--delete", metavar="DAY", help="such as 2026-12-28, or all. It can't be undone")
    args = parser.parse_args()
    files = days()
    if args.delete:
        chosen = [file for file in files if args.delete in ("all", file.stem)]
        for file in chosen:
            file.unlink()
        print(f"Deleted: {', '.join(file.stem for file in chosen) or 'nothing, there is no such day'}")
        return
    if not files:
        print("No conversations are kept.")
    for file in files[-max(1, args.days):]:
        print("\n".join(readable(file)), end="\n\n")


if __name__ == "__main__":
    main()
