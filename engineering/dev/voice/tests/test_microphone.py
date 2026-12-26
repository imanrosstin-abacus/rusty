import numpy as np
import pytest

from rusty_voice import microphone
from rusty_voice.microphone import FRAME, Microphone, MicrophoneError, record_sentence


def frames(pattern):
    """'s' is a frame with speech, '.' one without. Each frame holds its own number."""
    return [np.full(FRAME, i + 1, np.int16) for i, _ in enumerate(pattern)]


def record(pattern):
    all_frames = frames(pattern)
    result = record_sentence(
        iter(all_frames), lambda f: 0.9 if pattern[f[0] - 1] == "s" else 0.1)
    return None if result is None else (result[0], result[-1])  # first and last frame number


def test_sentence_with_a_short_pause():
    # 5 frames before the speech, and 8 frames (0.64 s) of silence after it
    assert record("." * 10 + "sssss" + "..." + "sssss" + "." * 20) == (6, 31)


def test_silence_gives_nothing():
    assert record("." * 500) is None


def test_a_click_is_ignored():
    assert record("...s" + "." * 200) is None
    first, last = record("...s" + "." * 20 + "ssssss" + "." * 20)
    assert first >= 15 and last == 38


def test_endless_speech_is_cut():
    first, last = record("s" * 1000)
    assert (last - first + 1) * microphone.FRAME_S == pytest.approx(15, abs=0.1)


def test_microphone_without_permission_is_explained():
    m = Microphone()
    for _ in range(50):
        m._frames.put((0, np.zeros(FRAME, np.int16)))
    with pytest.raises(MicrophoneError, match="Privacy"):
        list(m.frames())


def test_clear():
    m = Microphone()
    for i in (1, 2, 3):
        m._frames.put((i, np.full(FRAME, i, np.int16)))
    m.clear()
    m._frames.put((4, np.full(FRAME, 4, np.int16)))
    assert next(m.frames())[0] == 4
