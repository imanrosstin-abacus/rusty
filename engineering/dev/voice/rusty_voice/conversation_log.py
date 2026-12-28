"""Keeps the words of every conversation. Read them: python -m rusty_voice.conversation_log [--list]

One file a day, in the folder of the data that stays when a new version is installed. Only text, never sound. Every
conversation is a session with its own number. On Rusty, engineering/deploy/conversations.sh reads and deletes them from
another computer.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import logging
import os
import re
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

log = logging.getLogger("rusty.conversation_log")

FOLDER = Path(os.getenv("RUSTY_CONVERSATIONS", Path(__file__).parent.parent / "conversations"))
PERSON, RUSTY = "person", "rusty"
LAST = "last-session"  # the file with the last number, so that a number is never used twice
START = 40  # characters of the first words, in the list


@dataclass(frozen=True)
class Entry:
    time: datetime
    who: str
    text: str
    session: int | None  # None: Rusty said it by itself, or it is from before there were sessions


class ConversationLog:
    """`with log:` around a conversation makes it a session. It never raises, so that a full SD card doesn't silence Rusty."""

    def __init__(self, folder: Path = FOLDER, clock: Callable[[], datetime] = lambda: datetime.now().astimezone()):
        self._folder = folder
        self._clock = clock
        self._in_session = False
        self._session: int | None = None

    def __enter__(self) -> ConversationLog:
        self._in_session, self._session = True, None
        return self

    def __exit__(self, *_) -> None:
        self._in_session, self._session = False, None

    def add(self, who: str, text: str) -> None:
        now = self._clock()
        try:
            self._folder.mkdir(mode=0o700, parents=True, exist_ok=True)
            with _locked(self._folder):
                if self._in_session and self._session is None:  # only now, so that a wake-up without words gets none
                    self._session = _next_number(self._folder)
                entry = {"time": now.isoformat(timespec="seconds"), "session": self._session, "who": who, "text": text}
                with open(self._folder / f"{now:%Y-%m-%d}.jsonl", "a", encoding="utf-8", opener=_private) as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError as e:
            log.warning("can't keep the conversation: %s", e)


def _private(path: str, flags: int) -> int:
    return os.open(path, flags, 0o600)


@contextmanager
def _locked(folder: Path) -> Iterator[None]:
    """So that deleting never loses a line that Rusty adds at the same moment."""
    with open(folder / "lock", "w", opener=_private) as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def _next_number(folder: Path) -> int:
    try:
        last = int((folder / LAST).read_text())
    except (OSError, ValueError):
        last = max((entry.session or 0 for entry in entries(folder)), default=0)
    _write(folder / LAST, str(last + 1))
    return last + 1


def _write(file: Path, text: str) -> None:
    new = file.with_name(file.name + ".new")
    with open(new, "w", encoding="utf-8", opener=_private) as f:
        f.write(text)
    new.replace(file)  # never leaves half a file


def days(folder: Path = FOLDER) -> list[Path]:
    """The files, oldest first."""
    return sorted(file for file in folder.glob("*.jsonl") if re.fullmatch(r"\d{4}-\d\d-\d\d", file.stem))


def _entry(line: str) -> Entry | None:
    """None for half a line, when the power went off."""
    try:
        entry = json.loads(line)
        return Entry(datetime.fromisoformat(entry["time"]), entry["who"], entry["text"], entry.get("session"))
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def entries(folder: Path = FOLDER, last_days: int = 0) -> list[Entry]:
    """Of the last days with entries, or of all."""
    lines = [line for file in days(folder)[-last_days:] for line in file.read_text(encoding="utf-8").splitlines()]
    return [entry for entry in map(_entry, lines) if entry]


def delete_session(number: int, folder: Path = FOLDER) -> int:
    """Returns how many sentences are gone. A session after midnight can be in two files."""
    gone = 0
    with _locked(folder):
        for file in days(folder):
            lines = file.read_text(encoding="utf-8").splitlines(keepends=True)
            kept = [line for line in lines if (entry := _entry(line)) is None or entry.session != number]
            if len(kept) < len(lines):
                gone += len(lines) - len(kept)
                _write(file, "".join(kept)) if kept else file.unlink()
    return gone


def readable(chosen: list[Entry]) -> str:
    lines, before = [], None
    for entry in chosen:
        if before is None or entry.time.date() != before.time.date():
            lines += ["", f"{entry.time:%A, %B %d, %Y}"]
        if before is None or entry.session != before.session:
            lines += ["", f"Session {entry.session}" if entry.session else "Rusty by itself"]
        lines.append(f"  {entry.time:%H:%M:%S}  {'Rusty ' if entry.who == RUSTY else 'Person'}  {entry.text}")
        before = entry
    return "\n".join(lines[1:])


def overview(chosen: list[Entry]) -> str:
    sessions: dict[int, list[Entry]] = {}
    for entry in chosen:
        if entry.session:
            sessions.setdefault(entry.session, []).append(entry)
    if not sessions:
        return "There are no sessions in this time."
    lines = ["Session  Start             Minutes  Sentences  Begins with"]
    for number, said in sessions.items():
        minutes = (said[-1].time - said[0].time).total_seconds() / 60
        start = " ".join(said[0].text.split())
        start = start if len(start) <= START else start[:START - 3] + "..."
        lines.append(f"{number:7}  {said[0].time:%Y-%m-%d %H:%M}  {minutes:7.1f}  {len(said):9}  {start}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=1, help="how many of the last days with conversations")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--list", action="store_true", help="one line for each session")
    what.add_argument("--session", type=int, metavar="NUMBER", help="only this one")
    what.add_argument("--delete", metavar="WHAT", help="a session such as 12, a day such as 2026-12-28, or all. It can't be undone")
    args = parser.parse_args()
    if args.delete and args.delete.isdigit():
        gone = delete_session(int(args.delete)) if days() else 0
        print(f"Deleted: session {args.delete} with {gone} sentences" if gone else f"There is no session {args.delete}.")
    elif args.delete:
        chosen = [file for file in days() if args.delete in ("all", file.stem)]
        for file in chosen:
            file.unlink()
        print(f"Deleted: {', '.join(file.stem for file in chosen) or 'nothing, there is no such day'}")
    elif args.session is not None:
        chosen = [entry for entry in entries() if entry.session == args.session]
        if not chosen:
            raise SystemExit(f"There is no session {args.session}.")
        print(readable(chosen))
    else:
        chosen = entries(last_days=max(1, args.days))
        print("No conversations are kept." if not chosen else overview(chosen) if args.list else readable(chosen))


if __name__ == "__main__":
    main()
