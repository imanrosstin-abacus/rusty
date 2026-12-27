"""Says a sentence: python -m rusty_voice.say [--voice NAME] "Hello, I am Rusty."

With one of Groq's voices, such as autumn, the text goes to Groq. --save writes a file instead of playing it.
"""

import argparse
import logging
from pathlib import Path

import numpy as np

from .groq import VOICES, Groq, GroqError, as_wav, read_key
from .speech import DEFAULT_VOICE, Speaker, piper
from .usage import Usage


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    parser.add_argument("--save", type=Path, metavar="FILE.wav")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    try:
        voice = Groq(read_key(), usage=Usage()).voice(args.voice) if args.voice in VOICES else piper(args.voice)
        if args.save:
            sounds = list(voice(args.text))
            samples = np.concatenate([samples for samples, _ in sounds])
            args.save.write_bytes(as_wav(np.clip(samples * 32767, -32768, 32767), sounds[0][1]))
        else:
            Speaker(voice).say(args.text)
    except (FileNotFoundError, GroqError) as e:
        parser.exit(1, f"ERROR: {e}\n")


if __name__ == "__main__":
    main()
