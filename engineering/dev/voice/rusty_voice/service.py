"""Talks on the Pi, day and night: python -m rusty_voice.service

Without a microphone, a loudspeaker or a key it waits, and looks again. The words of a conversation
go into files of their own, see conversation_log.py, and never into the log.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

import numpy as np
from sounddevice import PortAudioError

from . import fixed, sound
from .conversation_log import ConversationLog
from .groq import Groq, GroqError, read_key
from .microphone import MicrophoneError
from .speech import Synthesize, all_louder, loudspeaker, with_fixed
from .talk import VOICE, run
from .usage import Usage

log = logging.getLogger("rusty.service")

AGAIN_S = 10
ALIVE = Path("/tmp/alive")
ALIVE_EVERY_S = 5


class Alive:
    """Touches a file now and then, so that compose.yaml sees when the program hangs. A long answer takes less than its 2 minutes."""

    def __init__(self, file: Path = ALIVE):
        self._file = file
        self._next = 0.0

    def __call__(self) -> None:
        if time.monotonic() >= self._next:
            self._file.touch()
            self._next = time.monotonic() + ALIVE_EVERY_S


def voice(groq: Groq) -> Synthesize:
    """When Groq can't speak, a fixed sentence says so, because the Pi is too slow to make a voice itself."""
    folder = fixed.FOLDER / VOICE
    nothing: Synthesize = lambda text: [(np.zeros(1, np.float32), 24_000)]
    only_fixed = with_fixed(nothing, folder)
    return all_louder(with_fixed(groq.voice(VOICE, backup=lambda text: only_fixed(fixed.NO_VOICE)), folder))


class Session:
    """Sets the volume again for each conversation. A short fault on USB resets the loudspeaker, and nobody is told.

    It does so on the side, so that the conversation doesn't wait.
    """

    def __init__(self, conversations: AbstractContextManager, set_levels: Callable[[], None]):
        self._conversations = conversations
        self._set_levels = set_levels

    def __enter__(self) -> None:
        threading.Thread(target=self._set_levels, name="levels", daemon=True).start()
        self._conversations.__enter__()

    def __exit__(self, *error) -> None:
        self._conversations.__exit__(*error)


def talk(alive: Alive) -> None:
    """Returns never. Raises when something is missing."""
    microphone, speaker = sound.use_best()
    if not microphone or not speaker:
        raise MicrophoneError(f"microphone: {microphone or 'missing'}, loudspeaker: {speaker or 'missing'}")
    groq = Groq(read_key(), usage=Usage())
    log.info("microphone: %s, loudspeaker: %s", microphone, speaker)
    sound.set_levels(microphone, speaker)
    conversations = ConversationLog()
    session = Session(conversations, lambda: sound.set_levels(microphone, speaker))
    run(groq, voice(groq), note=conversations.add, session=session, alive=alive, can_mute=True)


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(name)s: %(message)s")
    logging.getLogger("rusty").setLevel(logging.INFO)
    log.info("version %s", os.getenv("APP_VERSION", "dev"))
    alive, before = Alive(), ""
    while True:
        alive()
        started = time.monotonic()
        try:
            talk(alive)
        except (MicrophoneError, GroqError, OSError, PortAudioError) as e:
            if str(e) != before or time.monotonic() - started > AGAIN_S:  # not every 10 seconds the same
                log.warning("waiting: %s", e)
                before = str(e)
        loudspeaker.close()
        time.sleep(AGAIN_S)


if __name__ == "__main__":
    main()
