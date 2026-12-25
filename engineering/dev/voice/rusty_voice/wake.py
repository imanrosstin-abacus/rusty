"""Waits for a wake word, on this computer. Try it: python -m rusty_voice.wake

Our own words are in `wake-words`. Until "Hey Rusty" is there, it listens for "Hey Jarvis".
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np

log = logging.getLogger("rusty.wake")

OWN = Path(__file__).parent.parent / "wake-words"
RUSTY = OWN / "hey_rusty.onnx"
WAIT = OWN / "wait_wait_wait.onnx"  # only stops Rusty while it speaks
JARVIS = "hey_jarvis"  # ready-made. All three allow only non-commercial use
THRESHOLD = 0.4
WHILE_SPEAKING = 0.25  # words are harder to hear over Rusty, whose own voice scores 0.00
ALMOST = 0.1  # logged, to choose the threshold


class WakeWord:
    def __init__(self, score: Callable[[np.ndarray], float], reset: Callable[[], None] = lambda: None,
                 threshold: float = THRESHOLD):
        self._score = score
        self._reset = reset
        self._threshold = threshold
        self._almost = 0.0
        self.peak = 0.0  # the highest score since the last reset

    def reset(self) -> None:
        """Forgets the sound before, otherwise it hears the previous word again."""
        self.peak = self._almost = 0.0
        self._reset()

    def heard(self, frame: np.ndarray) -> bool:
        score = self._score(frame)
        self.peak = max(self.peak, score)
        if score >= self._threshold:
            log.info("wake word, score %.2f", score)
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

    "I'm Rusty" in its own voice sounds like "Hey Rusty". So the wake word does not count when Rusty says its name.
    """
    model = _model(str(RUSTY) if RUSTY.exists() else JARVIS, *([str(WAIT)] if WAIT.exists() else []))

    def word(but_not: str = "") -> WakeWord:
        return WakeWord(lambda frame: float(max((score for name, score in model.predict(frame).items()
                                                 if name != but_not), default=0)),
                        model.reset, WHILE_SPEAKING)

    any_word, without_name = word(), word(but_not=RUSTY.stem)
    return lambda text: without_name if "rusty" in text.lower() else any_word


def wake_word() -> WakeWord:
    model = _model(str(RUSTY) if RUSTY.exists() else JARVIS)
    return WakeWord(lambda frame: float(max(model.predict(frame).values())), model.reset)


def _model(*names: str):
    from openwakeword.model import Model

    return Model(wakeword_models=list(names), inference_framework="onnx")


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
