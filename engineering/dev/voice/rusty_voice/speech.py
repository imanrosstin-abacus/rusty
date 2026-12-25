"""Turns text into sound with Piper, on this computer."""

from __future__ import annotations

import logging
import queue
import threading
import time
from collections.abc import Callable, Iterable
from pathlib import Path

import numpy as np

log = logging.getLogger("rusty.speech")

VOICES = Path(__file__).parent.parent / "voices"
DEFAULT_VOICE = "en_US-hfc_female-medium"  # chosen by the user

_silenced = threading.Event()

# Text in, one (samples, samples per second) for every sentence out
Synthesize = Callable[[str], Iterable[tuple[np.ndarray, int]]]
# Plays the samples, and returns when they have been heard
Play = Callable[[np.ndarray, int], None]


def piper(name: str = DEFAULT_VOICE) -> Synthesize:
    from piper_tts import PiperVoice

    path = VOICES / f"{name}.onnx"
    if not path.exists():
        raise FileNotFoundError(f"no voice {name}. Run setup.sh, or choose one from {VOICES}")
    voice = PiperVoice.load(path)
    return lambda text: ((c.audio_float_array, c.sample_rate) for c in voice.synthesize(text))


def loudspeaker(samples: np.ndarray, rate: int) -> None:
    import sounddevice

    _silenced.clear()
    samples = np.asarray(samples, np.float32).reshape(-1, 1)
    piece = rate // 20
    # A buffer of 0.2 s, because this computer also listens meanwhile. sounddevice.play() ran dry
    with sounddevice.OutputStream(rate, channels=1, dtype="float32", latency=0.2) as stream:
        for i in range(0, len(samples), piece):
            if _silenced.is_set():
                stream.abort()
                return
            if stream.write(samples[i:i + piece]):
                log.warning("the sound ran dry")
        stream.stop()  # returns when everything was heard


def silence() -> None:
    """Ends what is playing, from another thread."""
    _silenced.set()


def chime(low: bool = False, wait: bool = True) -> None:
    """A short, soft tone: high when Rusty starts listening, low when it stops."""
    import sounddevice

    rate = 22_050
    t = np.arange(int(rate * 0.15)) / rate
    tone = 0.2 * np.sin(2 * np.pi * (440 if low else 880) * t) * np.sin(np.pi * t / 0.15)
    sounddevice.play(tone.astype(np.float32), rate, blocking=wait)


class Speaker:
    def __init__(self, synthesize: Synthesize, play: Play = loudspeaker,
                 silence: Callable[[], None] = silence):
        self._synthesize = synthesize
        self._play = play
        self._silence = silence
        self._interrupted = False

    def interrupt(self) -> None:
        """Stops speaking, from another thread. Harmless to call again."""
        self._interrupted = True
        self._silence()

    def say(self, text: str) -> float | None:
        """Speaks, and returns the seconds until the first sound. None if there was nothing to say.

        The next sentence is prepared while one is playing, so a long answer starts early.
        """
        self._interrupted = False
        started = time.monotonic()
        ready: queue.Queue = queue.Queue(maxsize=2)
        stop = threading.Event()

        def put(item) -> bool:
            while not stop.is_set():
                try:
                    ready.put(item, timeout=0.1)
                    return True
                except queue.Full:
                    pass
            return False

        def prepare() -> None:
            try:
                for sentence in self._synthesize(text):
                    if not put(sentence):
                        return
                put(None)
            except Exception as e:
                put(e)

        worker = threading.Thread(target=prepare, name="piper", daemon=True)
        worker.start()
        delay = None
        try:
            while (item := ready.get()) is not None and not self._interrupted:
                if isinstance(item, Exception):
                    raise item
                if delay is None:
                    delay = time.monotonic() - started
                    log.info("first sound after %.2f s", delay)
                self._play(*item)
        finally:
            stop.set()
            worker.join()
        return delay
