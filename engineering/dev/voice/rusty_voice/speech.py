"""Turns text into sound with Piper, on this computer."""

from __future__ import annotations

import io
import logging
import queue
import threading
import time
import wave
from collections.abc import Callable, Iterable
from pathlib import Path

import numpy as np

from . import fixed
from .echo import Played

log = logging.getLogger("rusty.speech")

VOICES = Path(__file__).parent.parent / "voices"
DEFAULT_VOICE = "en_US-hfc_female-medium"  # chosen by the user. Now the backup of Groq's voice, without internet

# Text in, one (samples, samples per second) for every sentence out
Synthesize = Callable[[str], Iterable[tuple[np.ndarray, int]]]
# Plays the samples. It may return a moment before the end, so that the next sentence follows without a gap
Play = Callable[[np.ndarray, int], None]


def piper(name: str = DEFAULT_VOICE) -> Synthesize:
    from piper_tts import PiperVoice

    path = VOICES / f"{name}.onnx"
    if not path.exists():
        raise FileNotFoundError(f"no voice {name}. Run setup.sh, or choose one from {VOICES}")
    voice = PiperVoice.load(path)  # about a second on the Mac
    return lambda text: ((c.audio_float_array, c.sample_rate) for c in voice.synthesize(text))


def from_wav(data: bytes) -> tuple[np.ndarray, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2:
            raise ValueError(f"{w.getsampwidth() * 8} bits a sample instead of 16")
        rate, channels = w.getframerate(), w.getnchannels()
        # A streamed file does not know its length, so read what is there
        samples = np.frombuffer(w.readframes(len(data)), "<i2")
    return samples.reshape(-1, channels)[:, 0].astype(np.float32) / 32768, rate


def as_samples(sound: np.ndarray) -> np.ndarray:
    """From -1..1 to 16-bit numbers."""
    return (np.clip(sound, -1, 1) * 32767).astype(np.int16)


def without_silence(samples: np.ndarray, rate: int) -> np.ndarray:
    """Groq leaves up to a second of silence before a sentence, and some sentences are quiet. Both are repaired."""
    loud = np.flatnonzero(np.abs(samples) > 0.01)
    if not len(loud):
        return samples
    around = rate // 20
    kept = samples[max(0, loud[0] - around):loud[-1] + around]
    return kept * max(1.0, 0.5 / np.abs(kept).max())


VOICE_RMS = 0.15  # of full scale, over the parts with sound. Groq's voice has about 0.1, with single peaks near the top
MOST_GAIN = 4.0
CEILING = 0.95
LIMIT_S = 0.02  # how gently the limiter turns down and up


def louder(samples: np.ndarray, rate: int) -> np.ndarray:
    """Makes a voice as loud as VOICE_RMS. A limiter holds down the few peaks that would not fit, so nothing is cut off."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d

    samples = np.asarray(samples, np.float32).reshape(-1)
    frame = rate // 20
    if len(samples) < frame:
        return samples
    power = np.mean(samples[:len(samples) // frame * frame].reshape(-1, frame) ** 2, axis=1)
    if power.max() < 1e-6:  # silence
        return samples
    rms = np.sqrt(power[power > power.max() / 100].mean())  # without the pauses
    samples = samples * float(np.clip(VOICE_RMS / rms, 1.0, MOST_GAIN))
    window = int(rate * LIMIT_S) | 1
    # The lowest gain nearby, then smoothed over the same time. So it is low enough when the peak arrives
    gain = np.minimum(1.0, CEILING / np.maximum(np.abs(samples), 1e-9))
    return samples * uniform_filter1d(minimum_filter1d(gain, window), window)


def all_louder(synthesize: Synthesize) -> Synthesize:
    return lambda text: ((louder(samples, rate), rate) for samples, rate in synthesize(text))


def with_fixed(synthesize: Synthesize, folder: Path) -> Synthesize:
    """Plays the sentences of `fixed` from their files, and leaves the others to `synthesize`."""
    known = {text: file for text in fixed.ALL if (file := fixed.path(text, folder)).exists()}
    if len(known) < len(fixed.ALL):
        log.warning("%d fixed sentences have no sound yet. Run python -m rusty_voice.fixed", len(fixed.ALL) - len(known))

    def fixed_or_new(text: str) -> Iterable[tuple[np.ndarray, int]]:
        if text not in known:
            return synthesize(text)
        samples, rate = from_wav(known[text].read_bytes())
        return [(without_silence(samples, rate), rate)]

    return fixed_or_new


PAUSE_S = 0.1  # between two sentences
STEADY_S = 0.4  # the room in the sound buffer grows in steps of up to 0.2 s


class Loudspeaker:
    """One stream for all sentences, because opening and closing one costs about a second on the Mac.

    PortAudio plays from a buffer of its own, so the sound doesn't crackle while Python listens as well.
    """

    AHEAD_S = 0.25  # how much is handed over in advance: also what is still heard after `silence()`

    def __init__(self) -> None:
        self._stream = None
        self._silenced = threading.Event()
        self._written = 0  # frames of the current stretch of sound without a gap
        self.played = Played()

    def open(self, rate: int = 24_000):
        """Takes about a second the first time, so call it when the program starts."""
        import sounddevice

        if self._stream is None or self._stream.samplerate != rate:
            self.close()
            self._stream = sounddevice.OutputStream(rate, channels=1, dtype="float32", latency=0.1)
            self._stream.start()
            self._room = self._empty(self._stream)
        return self._stream

    def __call__(self, samples: np.ndarray, rate: int) -> None:
        """Raises OSError when there is no sound, also not on the second try."""
        try:
            self._play(samples, rate)
        except Exception as e:  # PortAudio has errors of its own
            self.close()
            if self._silenced.is_set():
                return
            # A short fault on USB makes the open stream useless, although the loudspeaker is still there
            log.warning("the loudspeaker is opened again: %s", e)
            try:
                self._play(samples, rate)
            except Exception as again:
                self.close()  # for example, headphones were unplugged
                raise OSError(f"the loudspeaker failed: {again}") from again

    def _play(self, samples: np.ndarray, rate: int) -> None:
        cut_off = self._silenced.is_set()
        self._silenced.clear()
        stream = self.open(rate)
        samples = np.asarray(samples, np.float32).reshape(-1, 1)
        if self._room - stream.write_available > 0 and not cut_off:
            samples = np.concatenate([np.zeros((int(rate * PAUSE_S), 1), np.float32), samples])
        else:
            self.played.start()
            self._written = 0
        self.played.add(self._written, samples[:, 0], rate)
        self._written += len(samples)
        piece = rate // 20
        for i in range(0, len(samples), piece):
            self._until_waiting(stream, int(rate * self.AHEAD_S))
            if self._silenced.is_set():
                return
            if stream.write(samples[i:i + piece]) and i:
                log.warning("the sound ran dry")

    def finish(self) -> None:
        """Returns when everything has been heard."""
        if self._stream is not None:
            self._until_waiting(self._stream, 0)

    @staticmethod
    def _empty(stream) -> int:
        """The room in the buffer when nothing is waiting. It starts full of silence, so wait until that is gone."""
        end = time.monotonic() + 5
        room, since = 0, time.monotonic()
        while not room or time.monotonic() - since < STEADY_S:
            if time.monotonic() > end:
                raise OSError("the loudspeaker does not play")
            time.sleep(0.01)
            if (now := stream.write_available) != room:
                room, since = now, time.monotonic()
        return room

    def _until_waiting(self, stream, frames: int) -> None:
        """Returns when at most this many frames have not been played yet."""
        end = time.monotonic() + 2
        while self._room - stream.write_available > frames and not self._silenced.is_set():
            if time.monotonic() > end:
                raise OSError("the loudspeaker does not play")
            time.sleep(0.005)

    def silence(self) -> None:
        """Ends what is playing, from another thread."""
        self._silenced.set()

    def close(self) -> None:
        stream, self._stream = self._stream, None
        if stream is not None:
            stream.close()


loudspeaker = Loudspeaker()


def chime(low: bool = False, wait: bool = True) -> None:
    """A short, soft tone: high when Rusty starts listening, low when it stops."""
    import sounddevice

    rate = 22_050
    t = np.arange(int(rate * 0.15)) / rate
    tone = 0.2 * np.sin(2 * np.pi * (440 if low else 880) * t) * np.sin(np.pi * t / 0.15)
    sounddevice.play(tone.astype(np.float32), rate, blocking=wait)


class Speaker:
    def __init__(self, synthesize: Synthesize, play: Play = loudspeaker,
                 silence: Callable[[], None] = loudspeaker.silence,
                 finish: Callable[[], None] = loudspeaker.finish):
        self._synthesize = synthesize
        self._play = play
        self._silence = silence
        self._finish = finish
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
            self._finish()
        finally:
            stop.set()
            worker.join()
        return delay
