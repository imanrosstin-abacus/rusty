"""What only the Pi uses: choosing the sound devices, fixed sentences, and waiting for what is missing."""

import logging
import subprocess

import numpy as np
import pytest

from rusty_voice import fixed, service, sound
from rusty_voice.groq import Groq, as_wav
from rusty_voice.microphone import MicrophoneError
from rusty_voice.sound import cards, choose, config
from rusty_voice.speech import with_fixed

# As the Pi shows them, with a microphone and a loudspeaker on USB
CARDS = """\
 0 [Headphones     ]: bcm2835_headpho - bcm2835 Headphones
                      bcm2835 Headphones
 1 [vc4hdmi        ]: vc4-hdmi - vc4-hdmi
                      vc4-hdmi
 2 [Device         ]: USB-Audio - USB PnP Sound Device
                      C-Media USB PnP Sound Device at usb-3f980000.usb-1.2, full speed
 3 [UACDemoV10     ]: USB-Audio - UACDemoV1.0
                      Jieli Technology UACDemoV1.0 at usb-3f980000.usb-1.3, full speed
"""
HEADPHONES, HDMI = ("Headphones", False, False, True), ("vc4hdmi", False, False, True)


@pytest.fixture
def proc(tmp_path):
    (tmp_path / "cards").write_text(CARDS)
    for name in ("card0/pcm0p", "card1/pcm0p", "card2/pcm0c", "card3/pcm0p"):
        (tmp_path / name).mkdir(parents=True)
    return tmp_path


def test_usb_devices_win(proc):
    assert cards(proc)[0] == HEADPHONES and cards(proc)[2] == ("Device", True, True, False)
    assert choose(cards(proc)) == ("Device", "UACDemoV10")
    text = config("Device", "UACDemoV10")
    assert 'capture.pcm "plughw:CARD=Device"' in text and "hw:CARD=UACDemoV10" in text
    assert text.count("{") == text.count("}")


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
