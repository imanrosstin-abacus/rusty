"""Says a sentence: python -m rusty_voice.say [--voice NAME] "Hello, I am Rusty."

With one of Groq's voices, such as hannah, the text goes to Groq.
"""

import argparse
import logging

from .groq import VOICES, Groq, GroqError, read_key
from .speech import DEFAULT_VOICE, Speaker, piper
from .usage import Usage


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    try:
        voice = Groq(read_key(), usage=Usage()).voice(args.voice) if args.voice in VOICES else piper(args.voice)
        Speaker(voice).say(args.text)
    except (FileNotFoundError, GroqError) as e:
        parser.exit(1, f"ERROR: {e}\n")


if __name__ == "__main__":
    main()
