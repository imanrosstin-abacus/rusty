"""Gives the sound of the microphone in frames of 80 ms, and cuts out one sentence."""

from __future__ import annotations

import logging
import queue
import time
from collections import deque
from collections.abc import Callable, Iterator

import numpy as np

log = logging.getLogger("rusty.microphone")

RATE = 16_000
FRAME = 1280  # samples, 80 ms
FRAME_S = FRAME / RATE

START_S = 8  # give up when nobody speaks for this long
END_S = 0.6  # this much silence ends the sentence
MAX_S = 15
BEFORE_S = 0.4  # kept from before the first speech, so that no letter is lost
MIN_SPEECH_S = 0.24  # less is a click or a knock
SPEECH = 0.5  # score from which a frame counts as speech


class MicrophoneError(Exception):
    pass


class Microphone:
    """Use it with `with`. Sound is kept only in memory."""

    def __init__(self, alive: Callable[[], None] = lambda: None, can_mute: bool = False):
        """`alive` is called for every frame that the program takes. With `can_mute`, silence is no error."""
        self._alive = alive
        self._can_mute = can_mute
        self._starts: deque[float] = deque(maxlen=50)  # when it started, as each of the last frames suggests
        self._frames: queue.Queue = queue.Queue()  # (samples since the start, frame)
        self._count = 0
        self.started = 0.0  # on the clock time.monotonic()
        self.position = 0  # of the last frame that `next` gave

    def __enter__(self) -> Microphone:
        import sounddevice

        def callback(data, frames, _, status) -> None:
            if status:
                log.warning("microphone: %s", status)
            self._frames.put((self._count, np.frombuffer(bytes(data), dtype=np.int16)))
            self._count += frames
            # Again for every frame: the clock of a microphone can drift by seconds a day, and frames can get lost.
            # A frame can come late but never early, so the earliest is right
            self._starts.append(time.monotonic() - self._count / RATE)
            self.started = min(self._starts)

        try:
            self._stream = sounddevice.RawInputStream(
                samplerate=RATE, blocksize=FRAME, channels=1, dtype="int16", callback=callback)
            self._stream.start()
        except sounddevice.PortAudioError as e:
            raise MicrophoneError(f"can't open the microphone: {e}") from e
        return self

    def __exit__(self, *_) -> None:
        self._stream.stop()
        self._stream.close()

    def clear(self) -> None:
        """Forgets what was heard until now, such as Rusty's own voice."""
        while not self._frames.empty():
            self._frames.get_nowait()

    def next(self, timeout: float) -> np.ndarray | None:
        try:
            self.position, frame = self._frames.get(timeout=timeout)
            return frame
        except queue.Empty:
            return None

    def frames(self) -> Iterator[np.ndarray]:
        dead = 0
        while True:
            try:
                _, frame = self._frames.get(timeout=3)
            except queue.Empty:
                raise MicrophoneError("the microphone stopped sending sound") from None
            # A real microphone is never exactly silent. macOS sends zeros without permission.
            dead = 0 if frame.any() else dead + 1
            if self._can_mute and dead == round(3.2 / FRAME_S):
                log.info("the microphone is silent, so it is probably muted")
            if dead * FRAME_S > 3 and not self._can_mute:
                raise MicrophoneError(
                    "the microphone sends only silence. Allow it for this app in System Settings,"
                    " Privacy & Security, Microphone")
            self._alive()
            yield frame


def speech_detector() -> Callable[[np.ndarray], float]:
    """Returns a function that scores a frame from 0 (noise) to 1 (speech). It runs on this computer."""
    from openwakeword.vad import VAD

    vad = VAD()
    return lambda frame: float(vad.predict(frame, frame_size=FRAME // 2))


def record_sentence(
    frames: Iterator[np.ndarray], score: Callable[[np.ndarray], float], start_s: float = START_S,
) -> np.ndarray | None:
    """Returns the samples of one sentence, or None if nobody spoke."""
    before: deque = deque(maxlen=round(BEFORE_S / FRAME_S))
    sentence: list = []
    waited = silence = speech = 0.0
    for frame in frames:
        is_speech = score(frame) >= SPEECH
        if not sentence:
            waited += FRAME_S
            if not is_speech:
                if waited >= start_s:
                    return None
                before.append(frame)
                continue
            sentence, silence, speech = list(before), 0.0, 0.0
        sentence.append(frame)
        speech += FRAME_S * is_speech
        silence = 0.0 if is_speech else silence + FRAME_S
        waited += FRAME_S
        if silence >= END_S - 1e-9 and speech < MIN_SPEECH_S - 1e-9:
            before.extend(sentence)  # it was only a click, so keep waiting
            sentence = []
        elif silence >= END_S - 1e-9 or len(sentence) * FRAME_S >= MAX_S:
            return np.concatenate(sentence)
    return None
