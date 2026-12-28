import stat
import sys
from datetime import datetime, timedelta, timezone

import pytest

from rusty_voice import conversation_log
from rusty_voice.conversation_log import PERSON, RUSTY, ConversationLog, days, delete_session, entries, overview, readable

TORONTO = timezone(timedelta(hours=-5))


@pytest.fixture
def folder(tmp_path):
    return tmp_path / "conversations"


@pytest.fixture
def two(folder):
    """Two sessions around midnight, and a sentence of Rusty in between."""
    now = [datetime(2026, 12, 28, 23, 58, 30, tzinfo=TORONTO)]
    log = ConversationLog(folder, lambda: now[0])

    def add(seconds, who, text):
        now[0] += timedelta(seconds=seconds)
        log.add(who, text)

    with log:
        add(0, PERSON, "Is it dark?\nReally?")
        add(2, RUSTY, "Yes, it\u2019s dark.")
    add(20, RUSTY, "Whoa, I'm flying!")
    with log:
        pass  # a wake-up without words
    with log:
        add(60, PERSON, "Hi.")
        add(30, RUSTY, "Hello! This is a rather long greeting, only for the list.")
    return folder


def test_every_conversation_has_a_number(two):
    assert [entry.session for entry in entries(two)] == [1, 1, None, 2, 2]
    assert [file.stem for file in days(two)] == ["2026-12-28", "2026-12-29"]
    assert readable(entries(two)) == """\
Monday, December 28, 2026

Session 1
  23:58:30  Person  Is it dark?
Really?
  23:58:32  Rusty   Yes, it\u2019s dark.

Rusty by itself
  23:58:52  Rusty   Whoa, I'm flying!

Session 2
  23:59:52  Person  Hi.

Tuesday, December 29, 2026
  00:00:22  Rusty   Hello! This is a rather long greeting, only for the list."""
    assert overview(entries(two)).splitlines()[1:] == [
        "      1  2026-12-28 23:58      0.0          2  Is it dark? Really?",
        "      2  2026-12-28 23:59      0.5          2  Hi."]


def test_only_the_owner_can_read_it(two):
    assert stat.S_IMODE(two.stat().st_mode) == 0o700
    assert {stat.S_IMODE(file.stat().st_mode) for file in two.iterdir()} == {0o600}


def test_one_session_is_deleted_everywhere(two):
    assert delete_session(2, two) == 2 and delete_session(2, two) == 0
    assert [entry.session for entry in entries(two)] == [1, 1, None] and len(days(two)) == 1
    assert "Hi." not in "".join(file.read_text() for file in two.iterdir())


def test_a_number_is_never_used_twice(two):
    delete_session(2, two)
    for number, damaged in ((3, False), (4, True)):
        if damaged:
            (two / "last-session").write_text("?")
        with ConversationLog(two) as log:
            log.add(PERSON, "again")
        assert entries(two)[-1].session == number


def test_older_and_broken_lines_stay(folder):
    folder.mkdir()
    file = folder / "2026-12-28.jsonl"
    file.write_text('{"time": "2026-12-28T13:00:15-05:00", "who": "rusty", "text": "Careful!"}\n{"time": "2026-12\n')
    with ConversationLog(folder, lambda: datetime(2026, 12, 28, 14, tzinfo=TORONTO)) as log:
        log.add(PERSON, "one")
    assert [entry.session for entry in entries(folder)] == [None, 1]
    delete_session(1, folder)
    assert len(file.read_text().splitlines()) == 2


def test_a_full_card_does_not_stop_rusty(tmp_path, caplog):
    (tmp_path / "file").write_text("")
    ConversationLog(tmp_path / "file").add(PERSON, "secret words")
    assert "can't keep" in caplog.text and "secret" not in caplog.text


@pytest.fixture
def run(monkeypatch, capsys):
    def run(folder, *arguments):
        monkeypatch.setattr(sys, "argv", ["conversation_log", *arguments])
        for function in (conversation_log.days, conversation_log.delete_session):
            monkeypatch.setattr(function, "__defaults__", (folder,))
        monkeypatch.setattr(conversation_log.entries, "__defaults__", (folder, 0))
        conversation_log.main()
        return capsys.readouterr().out
    return run


def test_the_command(run, two, tmp_path):
    assert "No conversations" in run(tmp_path / "none") and "no session" in run(tmp_path / "none", "--delete", "1")
    assert "Hello!" in run(two) and "dark" not in run(two)
    assert "dark" in run(two, "--days", "2") and "dark" in run(two, "--days", "2", "--list")
    assert "Hi." in run(two, "--session", "2") and "dark" not in run(two, "--session", "2")
    with pytest.raises(SystemExit, match="no session 7"):
        run(two, "--session", "7")
    assert "session 2 with 2 sentences" in run(two, "--delete", "2") and "no session 2" in run(two, "--delete", "2")
    run(two, "--delete", "1")
    assert "no sessions" in run(two, "--list", "--days", "9")
    assert "nothing" in run(two, "--delete", "../other")
    assert "2026-12-28" in run(two, "--delete", "2026-12-28") and days(two) == []
