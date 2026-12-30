"""What only the Pi uses: choosing the sound devices, fixed sentences, and waiting for what is missing."""

import logging
import subprocess
import threading
from contextlib import nullcontext

import numpy as np
import pytest

from rusty_voice import fixed, service, sound
from rusty_voice.groq import Groq, as_wav
from rusty_voice.microphone import MicrophoneError
from rusty_voice.sound import cards, choose, config
from rusty_voice.speech import with_fixed

HEADPHONES, HDMI = ("Headphones", False, False, True), ("vc4hdmi", False, False, True)


@pytest.fixture
def devices(tmp_path):
    """As on the Pi, with a microphone and a loudspeaker on USB. The cards are links to where the hardware is."""
    folder = tmp_path / "class" / "sound"
    folder.mkdir(parents=True)
    for number, (name, bus) in enumerate((("vc4hdmi", "soc"), ("Headphones", "soc"), ("Device", "usb1"), ("UACDemoV10", "usb1"))):
        real = tmp_path / "devices" / bus / "sound" / f"card{number}"
        real.mkdir(parents=True)
        (real / "id").write_text(f"{name}\n")
        (folder / f"card{number}").symlink_to(real)
    for name in ("pcmC0D0p", "pcmC1D0p", "pcmC2D0c", "pcmC3D0p", "controlC2", "timer"):
        (folder / name).touch()
    return folder


def test_usb_devices_win(devices):
    assert cards(devices) == [HDMI, HEADPHONES, ("Device", True, True, False), ("UACDemoV10", True, False, True)]
    assert choose(cards(devices)) == ("Device", "UACDemoV10")
    text = config("Device", "UACDemoV10")
    assert 'capture.pcm "plughw:CARD=Device"' in text and "hw:CARD=UACDemoV10" in text
    assert text.count("{") == text.count("}")


def test_one_device_for_both():
    assert choose([HDMI, HEADPHONES, ("Microphone", True, True, True)]) == ("Microphone", "Microphone")


def test_levels(monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    asked = []

    def run(command, **_):
        asked.append(command[3:])
        return subprocess.CompletedProcess(command, "PCM" in command or "Headphone" in command)

    monkeypatch.setattr(sound.subprocess, "run", run)
    sound.set_levels("Microphone", "Microphone")
    assert ["Microphone", "sset", "Speaker", "playback", "40%", "unmute"] in asked
    assert ["Microphone", "sset", "Mic", "playback", "0%", "mute"] in asked
    assert "Speaker of Microphone: 40%" in caplog.text and "PCM" not in caplog.text
    sound.set_levels("Device", "UACDemoV10")
    assert ["UACDemoV10", "sset", "PCM", "playback", "75%", "unmute"] in asked


@pytest.mark.parametrize("setting, level", [("60", "60%"), ("", "75%"), ("0", "0%"), ("101", "75%"), ("loud", "75%")])
def test_volume_from_the_setting(monkeypatch, tmp_path, setting, level):
    asked = []
    monkeypatch.setattr(sound, "VOLUME_FILE", tmp_path / "sound.env")
    monkeypatch.setattr(sound.subprocess, "run", lambda command, **_: (
        asked.append(command[3:]), subprocess.CompletedProcess(command, 0))[1])
    (tmp_path / "sound.env").write_text(f"RUSTY_VOLUME={setting}\n")
    sound.set_levels("Device", "UACDemoV10")
    assert ["UACDemoV10", "sset", "PCM", "playback", level, "unmute"] in asked


def test_volume_is_set_again_for_each_conversation():
    done = threading.Semaphore(0)
    session = service.Session(nullcontext(), done.release)
    for _ in range(2):
        with session:
            assert done.acquire(timeout=2)
    assert not done.acquire(blocking=False)


def test_without_usb_devices(tmp_path):
    assert choose([HDMI, HEADPHONES]) == (None, "Headphones")
    assert choose(cards(tmp_path)) == (None, None)


def test_fixed_sentences_come_from_files(tmp_path, caplog):
    samples = np.arange(100, dtype=np.int16)
    fixed.path(fixed.NO_INTERNET, tmp_path).write_bytes(as_wav(samples, 24_000))
    asked = []
    speak = with_fixed(lambda text: asked.append(text) or [], tmp_path)
    assert "have no sound yet" in caplog.text
    [(spoken, rate)] = speak(fixed.NO_INTERNET)
    assert rate == 24_000 and np.allclose(spoken * 32768, samples) and not asked
    speak("Something else.")
    assert asked == ["Something else."]


def test_every_fixed_sentence_has_its_own_file():
    assert len({fixed.path(text) for text in fixed.ALL}) == len(fixed.ALL)


def test_says_that_it_has_no_voice(tmp_path, monkeypatch):
    import httpx

    folder = tmp_path / service.VOICE
    folder.mkdir()
    fixed.path(fixed.NO_VOICE, folder).write_bytes(as_wav(np.full(7, 1000), 24_000))
    monkeypatch.setattr(fixed, "FOLDER", tmp_path)
    groq = Groq("key", transport=httpx.MockTransport(lambda request: httpx.Response(429)))
    [(samples, _)] = service.voice(groq)("It is dark.")
    assert len(samples) == 7


def test_waits_and_logs_a_problem_once(monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    problems = iter(["no microphone", "no microphone", "no key"])

    def talk(alive):
        try:
            raise MicrophoneError(next(problems))
        except StopIteration:
            raise KeyboardInterrupt from None

    monkeypatch.setattr(service, "talk", talk)
    monkeypatch.setattr(service.time, "sleep", lambda s: None)
    monkeypatch.setattr(service.Alive, "__call__", lambda self: None)
    with pytest.raises(KeyboardInterrupt):
        service.main()
    assert caplog.text.count("waiting: no microphone") == 1 and "waiting: no key" in caplog.text


def test_alive(tmp_path):
    alive = service.Alive(tmp_path / "alive")
    alive()
    assert (tmp_path / "alive").exists()
