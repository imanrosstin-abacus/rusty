"""Waits for a wake word, on this computer. Try it: python -m rusty_voice.wake

Our own words are in `wake-words`. Until "Hey Rusty" is there, it listens for "Hey Jarvis".
"""

from __future__ import annotations

import logging
import re
import time
from collections import deque
from collections.abc import Callable, Iterator
from functools import lru_cache
from pathlib import Path

import numpy as np

from .microphone import FRAME

log = logging.getLogger("rusty.wake")

OWN = Path(__file__).parent.parent / "wake-words"
RUSTY = OWN / "hey_rusty.onnx"
HIGH = OWN / "hey_rusty_high.onnx"  # the same words, for children. It hears adults less well, so both listen
WAIT = OWN / "wait_wait_wait.onnx"  # only stops Rusty while it speaks
JARVIS = "hey_jarvis"  # ready-made. All three allow only non-commercial use
THRESHOLD = 0.4
WHILE_SPEAKING = 0.25  # words are harder to hear over Rusty, whose own voice scores 0.00
ALMOST = 0.1  # logged, to choose the threshold


class WakeWord:
    def __init__(self, score: Callable[[np.ndarray], float], reset: Callable[[], None] = lambda: None,
                 threshold: float = THRESHOLD, detail: Callable[[], str] = str):
        self._score = score
        self._reset = reset
        self._threshold = threshold
        self._detail = detail
        self._almost = 0.0
        self.peak = 0.0  # the highest score since the last reset

    def reset(self) -> None:
        """Forgets the sound before, otherwise it hears the previous word again."""
        self.peak = self._almost = 0.0
        self._reset()

    @property
    def was_heard(self) -> bool:
        """Since the last reset."""
        return self.peak >= self._threshold

    def heard(self, frame: np.ndarray) -> bool:
        score = self._score(frame)
        self.peak = max(self.peak, score)
        if score >= self._threshold:
            log.info("wake word, score %.2f %s", score, self._detail())
            self._almost = 0.0
            return True
        if score >= ALMOST:
            self._almost = max(self._almost, score)
        elif self._almost:
            log.info("almost a wake word, score %.2f", self._almost)
            self._almost = 0.0
        return False

    def wait(self, frames: Iterator[np.ndarray]) -> bool:
        """Returns True when it is heard, and False if the sound ends."""
        self.reset()
        return any(self.heard(frame) for frame in frames)


def wake_name() -> str:
    return "Hey Rusty" if RUSTY.exists() else "Hey Jarvis"


def interruption() -> Callable[[str], WakeWord]:
    """What stops Rusty while it says this text: the wake word, and "wait wait wait".

    "I'm Rusty" in its own voice sounds like "Hey Rusty". So a word does not count while Rusty says it itself.
    """
    model = _model()
    own_words = {"rusty": RUSTY.stem, "wait": WAIT.stem}
    return lambda text: _best_of(model, WHILE_SPEAKING, but_not=tuple(
        name for word, name in own_words.items() if re.search(rf"\b{word}\b", text.lower())))


def wake_word() -> WakeWord:
    return _best_of(_model(), THRESHOLD, but_not=(WAIT.stem,))


def _best_of(model, threshold: float, but_not: tuple[str, ...] = ()) -> WakeWord:
    """Listens with all words of the model, except those whose name begins with one of `but_not`."""
    scores: dict[str, float] = {}

    def score(frame: np.ndarray) -> float:
        scores.clear()
        scores.update((name, float(value)) for name, value in model.predict(frame).items()
                      if not name.startswith(but_not))
        return max(scores.values(), default=0.0)

    return WakeWord(score, model.reset, threshold,
                    lambda: "(" + ", ".join(f"{name} {value:.2f}" for name, value in scores.items()) + ")")


@lru_cache
def _model():
    """One for all words, because they share most of the work. It is never used for two things at once."""
    from openwakeword.model import Model

    own = [str(path) for path in (RUSTY, HIGH, WAIT) if path.exists()]
    model = Model(wakeword_models=own if RUSTY.exists() else [JARVIS, *own], inference_framework="onnx")
    features = model.preprocessor
    # It keeps 10 seconds of sound and copies all of it for every frame. It only needs the last one, and a bit
    features.raw_data_buffer = deque(maxlen=2 * FRAME)
    # Its reset computes 4 seconds of noise again, which takes over a second on the Pi. We keep the result
    empty = features.feature_buffer

    def reset() -> None:
        model.prediction_buffer.clear()
        features.raw_data_buffer.clear()
        features.melspectrogram_buffer = np.ones((76, 32))
        features.accumulated_samples = 0
        features.raw_data_remainder = np.empty(0)
        features.feature_buffer = empty

    model.reset = reset
    return model


def main() -> None:
    from .microphone import Microphone, MicrophoneError
    from .speech import chime

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
    word = wake_word()
    heard = 0
    try:
        with Microphone() as microphone:
            print(f'Say "{wake_name()}". Nothing is sent. Stop with Ctrl+C.', flush=True)
            while word.wait(microphone.frames()):
                heard += 1
                print(f"{time.strftime('%H:%M:%S')} heard, {heard} in total", flush=True)
                chime()
                microphone.clear()
    except MicrophoneError as e:
        raise SystemExit(f"ERROR: {e}") from e
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
