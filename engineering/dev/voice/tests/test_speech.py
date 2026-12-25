import threading
import time

import numpy as np
import pytest

from rusty_voice.speech import Speaker, piper


def sound(n):
    return np.full(10, n, dtype=np.float32), 22050


def test_plays_every_sentence_in_order():
    played = []
    speaker = Speaker(lambda text: (sound(int(n)) for n in text.split()),
                      lambda samples, rate: played.append((samples[0], rate)))
    assert speaker.say("1 2 3 4 5 6") is not None
    assert played == [(n, 22050) for n in range(1, 7)]


def test_nothing_to_say():
    assert Speaker(lambda text: [], None).say("") is None


def test_starts_before_the_whole_answer_is_ready():
    def slow(text):
        yield sound(1)
        assert first_played.wait(3)  # the second sentence comes only after the first was heard
        yield sound(2)

    first_played = threading.Event()
    assert Speaker(slow, lambda *_: first_played.set()).say("x") < 1


def test_piper_failure_is_raised():
    def broken(text):
        yield sound(1)
        raise RuntimeError("piper broke")

    with pytest.raises(RuntimeError, match="piper broke"):
        Speaker(broken, lambda *_: None).say("x")


def test_failing_loudspeaker_leaves_no_thread():
    def play(*_):
        raise OSError("no loudspeaker")

    before = threading.active_count()
    with pytest.raises(OSError):
        Speaker(lambda text: (sound(n) for n in range(100)), play).say("x")
    time.sleep(0.05)
    assert threading.active_count() == before


def test_missing_voice_is_explained():
    with pytest.raises(FileNotFoundError, match="setup.sh"):
        piper("xx_XX-nobody-low")
