"""Tests interrupting: Rusty tells a story, and you stop it. python -m rusty_voice.interrupt [--times 5]

Nothing is sent. Without anyone speaking, it shows whether Rusty interrupts itself.
"""

import argparse
import logging
import time

from .echo import EchoCanceller
from .microphone import Microphone, MicrophoneError
from .speech import Speaker, loudspeaker, piper
from .talk import say_unless_interrupted
from .wake import WAIT, interruption, wake_name

STORY = (
    "Once upon a time, a small robot lived on a big desk. Every morning it looked for the sun, and "
    "every evening it counted the lights in the room. One day, it heard a strange noise behind the "
    "books. It waited, and it listened. Was it the wind? Was it a mouse? The robot turned slowly, and "
    "there it was: a second robot, just as small and just as curious. They said hello, and from that "
    "day on, the desk was never quiet again.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--times", type=int, default=5)
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(name)s: %(message)s")
    for name in ("wake", "echo"):
        logging.getLogger(f"rusty.{name}").setLevel(logging.INFO)
    word, speaker = interruption()(STORY), Speaker(piper())
    loudspeaker.open()
    words = f'"{wake_name()}"' + (' or "wait wait wait"' if WAIT.exists() else "")
    print(f"Say {words} while Rusty speaks.", flush=True)
    try:
        with Microphone() as microphone:
            echo = EchoCanceller(loudspeaker.played)
            for i in range(args.times):
                print(f"[{i + 1} of {args.times}]", flush=True)
                started = time.monotonic()
                echo.loud = echo.left = 0.0
                say_unless_interrupted(STORY, speaker, microphone, word, echo)
                print(f"{time.monotonic() - started:.1f} s, highest score {word.peak:.2f},"
                      f" Rusty {echo.removed_db:.0f} dB quieter", flush=True)
                time.sleep(3)
    except MicrophoneError as e:
        raise SystemExit(f"ERROR: {e}") from e
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
