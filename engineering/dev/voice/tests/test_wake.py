import logging
from pathlib import Path

import numpy as np
import pytest

from rusty_voice.interrupt import STORY
from rusty_voice.microphone import FRAME, RATE
from rusty_voice.speech import DEFAULT_VOICE, VOICES
from rusty_voice.wake import RUSTY, WakeWord, interruption, wake_name, wake_word


def test_heard_and_reset_each_time(caplog):
    caplog.set_level(logging.INFO)
    resets = []
    word = WakeWord(lambda score: score, lambda: resets.append(1))
    frames = iter([0.0, 0.3, 0.35, 0.0, 0.9, 0.0, 0.8, 0.0])
    assert word.wait(frames) and word.wait(frames)
    assert not word.wait(frames)
    assert len(resets) == 3
    assert "almost a wake word, score 0.35" in caplog.text and "score 0.90" in caplog.text


def test_almost_heard_while_speaking_is_logged(caplog):
    caplog.set_level(logging.INFO)
    word = WakeWord(lambda score: score, threshold=0.25)
    assert [word.heard(s) for s in (0.0, 0.15, 0.2, 0.0, 0.3)] == [False] * 4 + [True]
    assert "almost a wake word, score 0.20" in caplog.text and word.peak == 0.3


def frames_of(sound):
    return iter([sound[i:i + FRAME] for i in range(0, len(sound) - FRAME, FRAME)])


def test_real_model_ignores_noise():
    openwakeword = pytest.importorskip("openwakeword")
    if not (Path(openwakeword.__file__).parent / "resources/models/hey_jarvis_v0.1.onnx").exists():
        pytest.skip("run setup.sh first")
    noise = np.random.default_rng(1).normal(0, 500, RATE * 20).astype(np.int16)
    assert not wake_word().wait(frames_of(noise))


@pytest.mark.skipif(not (VOICES / f"{DEFAULT_VOICE}.onnx").exists(), reason="run setup.sh first")
def test_real_model_with_rustys_voice():
    from rusty_voice.speech import piper

    def spoken(text):
        parts, rate = [], RATE
        for samples, rate in piper()(text):
            parts.append(samples)
        sound = np.concatenate(parts)
        t = np.arange(0, len(sound) / rate, 1 / RATE)
        sound = np.interp(t, np.arange(len(sound)) / rate, sound) * 20_000
        return np.pad(sound, (RATE, RATE)).astype(np.int16)

    word = wake_word()
    assert word.wait(frames_of(spoken(wake_name() + "!")))
    assert not word.wait(frames_of(np.zeros(RATE * 5, np.int16)))  # not the same one again
    assert not word.wait(frames_of(spoken("It is quite dark in here today, but I like the weather.")))


def test_rusty_can_say_its_own_name(monkeypatch):
    from rusty_voice import wake

    class Model:
        def predict(self, frame):
            return {"hey_rusty": frame[0], "hey_rusty_high": frame[0], "wait_wait_wait": frame[1]}

        def reset(self):
            pass

    monkeypatch.setattr(wake, "_model", lambda *names: Model())
    stop = interruption()
    assert stop("It is warm.").heard((0.9, 0.0))
    assert not stop("Hello! I'm Rusty.").heard((0.9, 0.0))
    assert stop("Hello! I'm Rusty.").heard((0.0, 0.9))
    assert not stop("Please wait, I'm thinking.").heard((0.0, 0.9))
    assert stop("Please wait, I'm thinking.").heard((0.9, 0.0))
    assert not stop("Wait, Rusty!").heard((0.9, 0.9))
    assert stop(STORY).heard((0.0, 0.9))  # it contains "waited", which does not sound like it
    assert RUSTY.stem == "hey_rusty"


def test_either_model_is_enough(monkeypatch, caplog):
    from rusty_voice import wake

    class Model:
        def predict(self, frame):
            return {"hey_rusty": frame[0], "hey_rusty_high": frame[1]}

        def reset(self):
            pass

    caplog.set_level(logging.INFO)
    monkeypatch.setattr(wake, "_model", lambda *names: Model())
    word = wake_word()
    assert word.heard((0.9, 0.0)) and word.heard((0.0, 0.9)) and not word.heard((0.3, 0.3))
    assert "(hey_rusty 0.00, hey_rusty_high 0.90)" in caplog.text
