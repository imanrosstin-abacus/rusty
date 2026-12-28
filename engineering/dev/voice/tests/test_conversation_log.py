import stat
import sys
from datetime import datetime, timedelta, timezone

import pytest

from rusty_voice import conversation_log
from rusty_voice.conversation_log import PERSON, RUSTY, ConversationLog, days, readable

TORONTO = timezone(timedelta(hours=-5))


@pytest.fixture
def folder(tmp_path):
    return tmp_path / "conversations"


def test_keeps_a_file_for_each_day(folder):
    now = [datetime(2026, 12, 28, 23, 58, 30, tzinfo=TORONTO)]
    log = ConversationLog(folder, lambda: now[0])
    log.add(PERSON, "Is it dark?\nReally?")
    now[0] += timedelta(seconds=2)
    log.add(RUSTY, "Yes, it\u2019s dark.")
    now[0] += timedelta(minutes=1, seconds=1)
    log.add(RUSTY, "Whoa, I'm flying!")
    now[0] += timedelta(minutes=1)
    log.add(PERSON, "Hi.")
    first, second = days(folder)
    assert first.stem == "2026-12-28" and second.stem == "2026-12-29"
    assert list(readable(first)) == [
        "Monday, December 28, 2026", "", "23:58:30  Person  Is it dark?\nReally?", "23:58:32  Rusty   Yes, it\u2019s dark.",
        "", "23:59:33  Rusty   Whoa, I'm flying!"]
    assert stat.S_IMODE(first.stat().st_mode) == 0o600 and stat.S_IMODE(folder.stat().st_mode) == 0o700


def test_half_a_line_is_skipped(folder):
    ConversationLog(folder).add(PERSON, "one")
    file = days(folder)[0]
    file.write_text(file.read_text() + '{"time": "2026-12')
    assert len(list(readable(file))) == 3


def test_a_full_card_does_not_stop_rusty(tmp_path, caplog):
    (tmp_path / "file").write_text("")
    ConversationLog(tmp_path / "file").add(PERSON, "secret words")
    assert "can't keep" in caplog.text and "secret" not in caplog.text


def test_read_and_delete(folder, monkeypatch, capsys):
    monkeypatch.setattr(conversation_log.days, "__defaults__", (folder,))

    def run(*arguments):
        monkeypatch.setattr(sys, "argv", ["conversation_log", *arguments])
        conversation_log.main()
        return capsys.readouterr().out

    assert "No conversations" in run()
    for day in (26, 27, 28):
        ConversationLog(folder, lambda: datetime(2026, 12, day, 12, tzinfo=TORONTO)).add(PERSON, f"day {day}")
    (folder / "other.txt").write_text("")
    assert "day 28" in run() and "day 27" not in run()
    assert "day 27" in run("--days", "2") and "day 26" not in run("--days", "2")
    assert "2026-12-27" in run("--delete", "2026-12-27") and "nothing" in run("--delete", "../other")
    assert len(days(folder)) == 2
    run("--delete", "all")
    assert days(folder) == [] and (folder / "other.txt").exists()
