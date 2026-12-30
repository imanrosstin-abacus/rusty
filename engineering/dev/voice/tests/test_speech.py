import sys
import threading
import time
import types

import numpy as np
import pytest

from rusty_voice import speech
from rusty_voice.speech import Loudspeaker, Speaker, piper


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


class Stream:
    """Plays 100 frames each time someone looks. It starts full of silence, as on the Mac."""

    opened = 0

    def __init__(self, rate, **_):
        self.samplerate, self.waiting, self.most, self.written = rate, 1000, 0, 0
        self.on_write, self.closed = lambda: None, False
        Stream.opened += 1

    def start(self):
        pass

    def close(self):
        self.closed = True

    @property
    def write_available(self):
        self.waiting = max(0, self.waiting - 100)
        return 20_000 - self.waiting

    def write(self, piece):
        self.waiting += len(piece)
        self.written += len(piece)
        self.most = max(self.most, self.waiting)
        self.on_write()


@pytest.fixture
def play(monkeypatch):
    monkeypatch.setitem(sys.modules, "sounddevice", types.SimpleNamespace(OutputStream=Stream))
    monkeypatch.setattr(Stream, "opened", 0)
    monkeypatch.setattr(speech, "STEADY_S", 0.05)
    return Loudspeaker()


def test_loudspeaker_plays_all_in_one_stream(play):
    play(np.zeros(12_500), 10_000)
    play(np.zeros(500), 10_000)
    play.finish()
    stream = play._stream
    assert Stream.opened == 1 and stream.written == 13_000 + 10_000 * speech.PAUSE_S
    assert play.played.stretch == 1  # the sentences followed each other without a gap
    assert play._room == 20_000
    assert stream.waiting == 0  # it returned when everything was heard
    assert stream.most <= 10_000 * Loudspeaker.AHEAD_S + 500


def test_loudspeaker_can_be_silenced_and_used_again(play):
    play(np.zeros(500), 10_000)
    stream = play._stream
    stream.on_write = play.silence
    play(np.zeros(10_000), 10_000)
    assert stream.written == 1000
    stream.on_write = lambda: None
    play(np.zeros(1000), 10_000)
    assert stream.written == 2000 and Stream.opened == 1


def test_unplugged_loudspeaker_is_opened_again(play):
    play(np.zeros(500), 10_000)
    stream = play._stream

    def unplugged():
        raise OSError("gone")

    stream.on_write = unplugged
    play(np.zeros(500), 10_000)
    assert stream.closed and Stream.opened == 2 and play._stream.written == 500  # the sentence is not lost


def test_loudspeaker_that_is_gone(play, monkeypatch):
    class PortAudioError(Exception):
        """Not an OSError, as in sounddevice."""

    def write(self, samples):
        raise PortAudioError("No such device")

    monkeypatch.setattr(Stream, "write", write)
    with pytest.raises(OSError, match="No such device"):
        play(np.zeros(500), 10_000)
    assert Stream.opened == 2 and play._stream is None


def test_silence_around_a_sentence_is_cut_and_a_quiet_one_is_louder():
    from rusty_voice.speech import without_silence

    quiet = np.concatenate([np.full(900, 0.001), np.full(500, 0.2), np.full(900, -0.001)]).astype(np.float32)
    sound = without_silence(quiet, 1000)
    assert 590 <= len(sound) <= 600 and sound.max() == pytest.approx(0.5)
    loud = np.full(100, 0.9, np.float32)
    assert (without_silence(loud, 1000) == loud).all()
    assert len(without_silence(np.zeros(5, np.float32), 1000)) == 5


def test_a_voice_gets_louder_without_being_cut_off():
    rate = 24_000
    t = np.arange(rate) / rate
    quiet = (0.1 * np.sin(2 * np.pi * 200 * t)).astype(np.float32)
    quiet[rate // 2:] = 0  # a pause doesn't count
    quiet[6000:6010] = 0.8  # one short peak
    loud = speech.louder(quiet, rate)
    assert loud.dtype == np.float32 and len(loud) == rate
    assert np.abs(loud).max() <= speech.CEILING + 1e-3 and not loud[rate // 2 + 10:].any()
    assert np.sqrt(np.mean(loud[:5000] ** 2)) == pytest.approx(speech.VOICE_RMS, rel=0.15)
    assert np.allclose(speech.louder(loud, rate), loud, atol=0.05)  # a loud voice stays as it is
    assert not speech.louder(np.zeros(rate, np.float32), rate).any()
    assert len(speech.louder(np.ones(3, np.float32), rate)) == 3
