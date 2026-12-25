"""Shows what you say as text: python -m rusty_voice.hear [--times 5]"""

import argparse
import logging
import time

from .groq import Groq, GroqError, read_key
from .microphone import RATE, Microphone, MicrophoneError, record_sentence, speech_detector
from .usage import Usage


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--times", type=int, default=1)
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(name)s: %(message)s")
    logging.getLogger("rusty").setLevel(logging.INFO)
    try:
        groq = Groq(read_key(), usage=Usage())
        score = speech_detector()
        with Microphone() as microphone:
            for i in range(args.times):
                print(f"\n[{i + 1} of {args.times}] Speak now.", flush=True)
                microphone.clear()
                samples = record_sentence(microphone.frames(), score)
                if samples is None:
                    print("I heard nobody, so nothing was sent.")
                    continue
                started = time.monotonic()
                text = groq.transcribe(samples, RATE)
                delay = time.monotonic() - started
                print(f"You said: {text or '(no speech)'}")
                print(f"({len(samples) / RATE:.1f} s of sound, text after {delay:.2f} s)")
    except (MicrophoneError, GroqError) as e:
        parser.exit(1, f"ERROR: {e}\n")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
