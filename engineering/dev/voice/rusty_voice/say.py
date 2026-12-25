"""Says a sentence: python -m rusty_voice.say [--voice NAME] "Hello, I am Rusty." """

import argparse
import logging

from .speech import DEFAULT_VOICE, Speaker, piper


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    try:
        speaker = Speaker(piper(args.voice))
    except FileNotFoundError as e:
        parser.exit(1, f"ERROR: {e}\n")
    speaker.say(args.text)


if __name__ == "__main__":
    main()
