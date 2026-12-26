"""Removes Rusty's own voice from the sound of the microphone, so that it hears you while it speaks.

We know exactly what the loudspeaker plays. An adaptive filter learns how that arrives at the microphone, through
the loudspeaker and the room, and subtracts it. Nothing else is changed, so your voice stays as it is.
"""

from __future__ import annotations

import logging
import time
from collections import deque

import numpy as np
from scipy.signal import resample_poly  # loaded here, because it takes too long at the first sentence

from .microphone import FRAME, RATE

log = logging.getLogger("rusty.echo")

KEEP_S = 8  # of what was played
LISTEN_S = 1.5  # of speech, to find the delay between loudspeaker and microphone
FIRST_S, AGAIN_S = 0.8, 0.24  # the first search, and the next ones until it is found
CLEAR = 8  # how far the best delay must stand out
EARLY = RATE // 100  # the filter begins 10 ms before the sound arrives, in case the delay is not exact


class Played:
    """What the loudspeaker plays, at the rate of the microphone.

    Sentences that follow each other without a gap form a stretch. Within one, the delay to the microphone is constant.
    """

    def __init__(self) -> None:
        self.stretch = 0
        self.started = 0.0  # on the clock time.monotonic()
        self._parts: deque[tuple[int, np.ndarray]] = deque()

    def start(self) -> None:
        """After a gap."""
        self._parts = deque()
        self.started = time.monotonic()
        self.stretch += 1

    def add(self, start: int, samples: np.ndarray, rate: int) -> None:
        """`start` is counted from the start of the stretch, at the given rate."""
        if rate != RATE:
            divisor = np.gcd(rate, RATE)
            samples = resample_poly(samples, RATE // divisor, rate // divisor)
        start = round(start * RATE / rate)
        while len(self._parts) > 1 and self._parts[1][0] < start - KEEP_S * RATE:
            self._parts.popleft()
        self._parts.append((start, samples))

    def get(self, start: int, stop: int) -> np.ndarray:
        """Silence where nothing was played."""
        sound = np.zeros(stop - start)
        for begin, samples in list(self._parts):
            a, b = max(start, begin), min(stop, begin + len(samples))
            if a < b:
                sound[a - start:b - start] += samples[a - begin:b - begin]
        return sound


class Filter:
    """A frequency domain Kalman filter in parts (Kuech and Enzner). It copes with two voices at once."""

    BLOCK = 320  # 20 ms
    PARTS = 10  # 0.2 s of echo
    KEEP = 0.9995 ** 2  # how steady the room is
    SMOOTH = 0.5

    def __init__(self) -> None:
        shape = (self.PARTS, self.BLOCK + 1)
        self._echo_path = np.zeros(shape, complex)
        self._unsure = np.ones(shape)
        self._noise = np.full(self.BLOCK + 1, 1e-3)
        self.pause()

    def pause(self) -> None:
        """Call it when sound was left out. What it learned stays, but it learns fast again."""
        self._unsure = np.maximum(self._unsure, 0.1)
        self._spectra = np.zeros((self.PARTS, self.BLOCK + 1), complex)
        self._before = np.zeros(self.BLOCK)

    def __call__(self, heard: np.ndarray, played: np.ndarray) -> np.ndarray:
        n = self.BLOCK
        self._spectra = np.roll(self._spectra, 1, axis=0)
        self._spectra[0] = np.fft.rfft(np.concatenate([self._before, played]))
        self._before = played.copy()
        rest = heard - np.fft.irfft((self._spectra * self._echo_path).sum(axis=0))[n:]
        error = np.fft.rfft(np.concatenate([np.zeros(n), rest]))
        self._noise = self.SMOOTH * self._noise + (1 - self.SMOOTH) * np.abs(error) ** 2
        power = (np.abs(self._spectra) ** 2 * self._unsure).sum(axis=0)
        gain = self._unsure * np.conj(self._spectra) / (power / 2 + self._noise + 1e-8)
        step = np.fft.irfft(gain * error, axis=1)
        step[:, n:] = 0
        self._echo_path += np.fft.rfft(step, axis=1)
        # Not below 0.8: one loud moment at the start must not make it so sure that it stops learning
        known = np.clip(1 - (gain * self._spectra).real / 2, 0.8, 1)
        self._unsure = self.KEEP * known * self._unsure + (1 - self.KEEP) * np.abs(self._echo_path) ** 2
        return rest


class EchoCanceller:
    """Give it each frame of the microphone, with its position in samples since the microphone started."""

    def __init__(self, played: Played):
        self._played = played
        self._filter = Filter()
        self._stretch = self._next = None
        self._delay: int | None = None
        self._recent: deque[np.ndarray] = deque(maxlen=round(LISTEN_S * RATE / FRAME))
        self._until_search = 0
        self.loud = self.left = 0.0  # energy of the microphone before and after

    @property
    def removed_db(self) -> float:
        return 10 * np.log10((self.loud + 1e-12) / (self.left + 1e-12))

    def clean(self, frame: np.ndarray, position: int, microphone_started: float) -> np.ndarray:
        if self._stretch != self._played.stretch:
            self._stretch, self._delay = self._played.stretch, None
            self._next = None
        if position != self._next:
            self._recent.clear()
            self._filter.pause()
            self._until_search = FIRST_S * RATE
        self._next = position + len(frame)
        heard = frame / 32768
        self._recent.append(heard)
        self._until_search -= len(frame)
        if self._until_search <= 0:
            self._until_search = (AGAIN_S if self._delay is None else LISTEN_S) * RATE
            self._find_delay(self._next, microphone_started)
        if self._delay is None:
            return frame
        rest = self._subtract(heard, position)
        self.loud += float(heard @ heard)
        self.left += float(rest @ rest)
        return np.clip(rest * 32768, -32768, 32767).astype(np.int16)

    def _subtract(self, heard: np.ndarray, position: int) -> np.ndarray:
        start = position - self._delay + EARLY
        played = self._played.get(start, start + len(heard))
        n = Filter.BLOCK
        return np.concatenate([self._filter(heard[i:i + n], played[i:i + n]) for i in range(0, len(heard), n)])

    def _find_delay(self, end: int, microphone_started: float) -> None:
        """Slides what was played along what was heard. Where they fit best, that is the delay."""
        heard = np.concatenate(self._recent)
        # Both count from their own start. The rest is the time in the buffers and in the air, up to 1.5 s
        guess = int((self._played.started - microphone_started) * RATE)
        first, most = guess - RATE // 4, guess + 3 * RATE // 2
        start = end - len(heard)
        played = self._played.get(start - most, end - first)
        if not played.any():
            return
        size = 2 ** int(np.ceil(np.log2(len(played) + len(heard))))
        cross = np.fft.rfft(played, size) * np.conj(np.fft.rfft(heard, size))
        hz = np.fft.rfftfreq(size, 1 / RATE)
        cross[(hz < 200) | (hz > 4000)] = 0
        fit = np.abs(np.fft.irfft(cross / (np.abs(cross) + 1e-12), size)[:most - first + 1])
        best = int(fit.argmax())
        if fit[best] < CLEAR * np.sqrt(np.mean(fit ** 2)):
            return  # for example because the sound is off
        delay = most - best
        if self._delay is not None and abs(delay - self._delay) < EARLY:
            return
        log.info("the echo comes after %.0f ms", (delay - guess) / RATE * 1000)
        self._delay = delay
        self._filter.pause()
        self._subtract(heard[:-FRAME], start)  # learn from it at once
