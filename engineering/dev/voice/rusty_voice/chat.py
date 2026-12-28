"""Answers typed questions, without microphone: python -m rusty_voice.chat [--speak]"""

import argparse
import logging
import time

from .brain import Brain
from .drive import Drive
from .groq import Groq, GroqError, read_key
from .senses import Senses
from .speech import Speaker, piper
from .usage import Usage


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("questions", nargs="*", help="without any, you can type them")
    parser.add_argument("--speak", action="store_true")
    parser.add_argument("--separate", action="store_true", help="forget between the questions")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(name)s: %(message)s")
    logging.getLogger("rusty").setLevel(logging.INFO)
    try:
        brain = Brain(Groq(read_key(), usage=Usage()), Senses(), Drive())
    except GroqError as e:
        parser.exit(1, f"ERROR: {e}\n")
    speaker = Speaker(piper()) if args.speak else None
    try:
        for question in args.questions or iter(lambda: input("\nYou: "), ""):
            if args.questions:
                print(f"\nYou: {question}")
            started = time.monotonic()
            try:
                reply = brain.answer(question)
            except GroqError as e:
                logging.getLogger("rusty").warning("%s", e)
                reply = e.spoken
            print(f"Rusty: {reply}  ({time.monotonic() - started:.2f} s)", flush=True)
            if speaker:
                speaker.say(reply)
            if args.separate:
                brain.forget()
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    main()
