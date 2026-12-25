"""Waits for "Hey Jarvis", on this computer. Try it: python -m rusty_voice.wake"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterator

import numpy as np

log = logging.getLogger("rusty.wake")

MODEL = "hey_jarvis"  # its license allows only non-commercial use
THRESHOLD = 0.4
ALMOST = 0.1  # logged, to choose the threshold


class WakeWord:
    def __init__(self, score: Callable[[np.ndarray], float], reset: Callable[[], None] = lambda: None):
        self._score = score
        self._reset = reset

    def wait(self, frames: Iterator[np.ndarray]) -> bool:
        """Returns True when it is heard, and False if the sound ends."""
        self._reset()  # otherwise it hears the previous wake word again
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


def wake_word() -> WakeWord:
    from openwakeword.model import Model

    model = Model(wakeword_models=[MODEL], inference_framework="onnx")
    return WakeWord(lambda frame: float(max(model.predict(frame).values())), model.reset)


def main() -> None:
    from .microphone import Microphone, MicrophoneError
    from .speech import chime

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
    word = wake_word()
    heard = 0
    try:
        with Microphone() as microphone:
            print('Say "Hey Jarvis". Nothing is sent. Stop with Ctrl+C.', flush=True)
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
