import numpy as np
import pytest

from rusty_voice.echo import EchoCanceller, Played
from rusty_voice.microphone import FRAME, RATE


def speech(seconds, seed):
    """Noise that swells and fades like syllables."""
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    noise = np.convolve(rng.normal(size=n), np.ones(6) / 6, "same")
    return noise * (np.sin(2 * np.pi * 3 * np.arange(n) / RATE + seed) > -0.3) * 0.1


def level(sound):
    return 20 * np.log10(np.sqrt(np.mean(sound ** 2)) + 1e-9)


def listen(canceller, sound, started, first=0):
    sound = np.clip(sound * 32768, -32768, 32767).astype(np.int16)
    return np.concatenate([canceller.clean(sound[i:i + FRAME], first + i, started)
                           for i in range(0, len(sound) - FRAME + 1, FRAME)]) / 32768


@pytest.fixture
def room():
    """Returns (played, the time when the microphone started, what it hears of the loudspeaker)."""
    played = Played()
    voice = speech(8, 1)
    played.start()
    played.add(0, voice, RATE)
    # The microphone started 1 s earlier, and the echo comes 0.4 s after it was played
    delay = RATE + int(0.4 * RATE)
    path = np.random.default_rng(2).normal(size=1600) * np.exp(-np.arange(1600) / 300) * 0.3
    echo = np.concatenate([np.zeros(delay), np.convolve(voice, path)])[:9 * RATE]
    return played, played.started - 1, echo


def test_removes_rusty_and_keeps_you(room):
    played, started, echo = room
    you = np.zeros_like(echo)
    you[6 * RATE:7 * RATE] = speech(1, 5)
    canceller = EchoCanceller(played)
    rest = listen(canceller, echo + you, started)
    alone, together = slice(4 * RATE, 6 * RATE), slice(6 * RATE, 7 * RATE)
    assert level(rest[alone]) < level(echo[alone]) - 20
    assert level(rest[together] - you[together]) < level(you[together]) - 10
    assert canceller.removed_db > 3


def test_changes_nothing_when_rusty_is_silent():
    played = Played()
    you = speech(3, 5)
    rest = listen(EchoCanceller(played), you, played.started)
    assert np.allclose(rest, you[:len(rest)], atol=1e-4)


def test_keeps_what_it_learned_after_a_break(room):
    played, started, echo = room
    canceller = EchoCanceller(played)
    listen(canceller, echo[:5 * RATE], started)
    later = 6 * RATE
    rest = listen(canceller, echo[later:], started, first=later)
    part = slice(RATE // 2, 2 * RATE)
    assert level(rest[part]) < level(echo[later:][part]) - 15


def test_finds_the_new_delay_after_a_gap(room):
    played, started, echo = room
    canceller = EchoCanceller(played)
    listen(canceller, echo[:5 * RATE], started)
    voice = speech(4, 7)
    played.start()
    played.started = started + 10
    played.add(0, voice, RATE)
    echo = np.concatenate([np.zeros(int(0.6 * RATE)), voice * 0.3])[:4 * RATE]
    rest = listen(canceller, echo, started, first=10 * RATE)
    part = slice(3 * RATE, int(3.9 * RATE))
    assert level(rest[part]) < level(echo[part]) - 15


def test_what_was_played_is_converted_and_forgotten():
    played = Played()
    played.start()
    for i in range(12):
        played.add(i * 22_050, np.full(22_050, i + 1.0), 22_050)
    middle = int(8.5 * RATE)
    assert played.get(middle, middle + 1)[0] == pytest.approx(9, abs=0.1)
    assert len(played.get(0, RATE)) == RATE
    assert not played.get(0, RATE // 2).any() and not played.get(-100, 0).any()
