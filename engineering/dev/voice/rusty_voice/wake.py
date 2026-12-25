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
ALMOST = 0.1  # logged, to choose the threshold


class WakeWord:
    def __init__(self, score: Callable[[np.ndarray], float], reset: Callable[[], None] = lambda: None):
        self._score = score
        self._reset = reset
        self.peak = 0.0  # the highest score since the last reset

    def reset(self) -> None:
        """Forgets the sound before, otherwise it hears the previous word again."""
        self.peak = 0.0
        self._reset()

    def heard(self, frame: np.ndarray) -> bool:
        score = self._score(frame)
        self.peak = max(self.peak, score)
        if score >= THRESHOLD:
            log.info("wake word, score %.2f", score)
        return score >= THRESHOLD

    def wait(self, frames: Iterator[np.ndarray]) -> bool:
        """Returns True when it is heard, and False if the sound ends."""
        self.reset()
        peak = 0.0
        for frame in frames:
            score = self._score(frame)
            if score >= THRESHOLD:
                log.info("wake word, score %.2f", score)
                return True
            if score < ALMOST and peak:
                log.info("almost a wake word, score %.2f", peak)
                peak = 0.0
            elif score >= ALMOST:
                peak = max(peak, score)
        return False


def wake_name() -> str:
    return "Hey Rusty" if RUSTY.exists() else "Hey Jarvis"


def wake_word() -> WakeWord:
    return load(str(RUSTY) if RUSTY.exists() else JARVIS)


def interruption() -> WakeWord:
    """What stops Rusty while it speaks: the wake word, and "wait wait wait"."""
    return load(str(RUSTY) if RUSTY.exists() else JARVIS, *([str(WAIT)] if WAIT.exists() else []))


def load(*models: str) -> WakeWord:
    from openwakeword.model import Model

    model = Model(wakeword_models=list(models), inference_framework="onnx")
    return WakeWord(lambda frame: float(max(model.predict(frame).values())), model.reset)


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
