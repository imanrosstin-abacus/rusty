"""The sentences that never change. Make their sound once: python -m rusty_voice.fixed

Then Rusty can say them without internet, at once, and without a request to Groq.
"""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path

NO_KEY = "I don't have a key for my ears and brain yet."
BAD_KEY = "My key was refused. Please check it."
NO_BUDGET = "I have used up my budget for today. Let's talk again tomorrow."
NO_MONTH = "I have used up my budget for this month. Please ask the person who looks after me."
NO_REQUESTS = "That was a lot of talking! I need a little break. Please try again later."
NO_INTERNET = "I have no internet, so I can't answer."
SLOW = "My brain is slow right now. Please try again."
BROKEN = "Something went wrong in my brain. Please try again."
NO_VOICE = "I have an answer, but I can't say it right now. Please try again later."
EMPTY = "Oops! Now I don't know what to say!"
TOO_HARD = "That was too complicated for me."
BREAK = "We have talked for a while, so I'll take a break. Call me if you need me."
BYE = "Okay, bye bye! Talk to you soon!"
FORWARD = "Okay, forward!"
BACK = "Okay, going back!"
LEFT = "Okay, turning left!"
RIGHT = "Okay, turning right!"
STANDING = "I'm standing still."
CANT_DRIVE = "I can't drive yet, but I can't wait to try it!"
CANT_COME = "I'd love to, but I can't see where you are. Will you come to me?"
CANT_FIND = "I'd love to, but I can't find my way there yet. I'm still learning, one small step at a time."
# Only when someone asks. A sign tells people that Rusty records, so it never says so by itself
KEEPS = "Yes, I write down what we say, but I don't keep the sound."
NO_OLD_TALKS = "I can't look back at older talks yet. What shall we talk about now?"
CANT_FORGET = "I can't erase anything myself, sorry!"
NO_WHEELS = "My wheels don't answer."
BUSY = "Someone else is driving me right now."
LOW_BATTERY = "My battery is low, so I'm staying right here. Can you plug me in?"
CHARGING = "I'm charging, so I can't move until the cable is out."

# When something happens, Rusty speaks first. rusty-pi gives the names
EVENTS = {
    "picked up": ("Whoa, I'm flying!", "Ooh, where are we going?", "Hold me tight, please!"),
    "temperature drop": ("Brr, it's getting cold in here.", "Did someone open a window?"),
}

ALL = (NO_KEY, BAD_KEY, NO_BUDGET, NO_MONTH, NO_REQUESTS, NO_INTERNET, SLOW, BROKEN, NO_VOICE, EMPTY, TOO_HARD, BREAK, BYE,
       FORWARD, BACK, LEFT, RIGHT, STANDING, CANT_DRIVE, CANT_COME, CANT_FIND, KEEPS, NO_OLD_TALKS, CANT_FORGET, NO_WHEELS, BUSY, LOW_BATTERY, CHARGING,
       *(text for texts in EVENTS.values() for text in texts))
FOLDER = Path(__file__).parent.parent / "voices" / "fixed"
BETWEEN_S = 1  # between two requests. Groq's free plan would need 7


def path(text: str, folder: Path = FOLDER) -> Path:
    return folder / (re.sub(r"[^a-z]+", "-", text.lower().replace("'", "")).strip("-") + ".wav")


def main() -> None:
    from .groq import Groq, GroqError, as_wav, read_key
    from .speech import as_samples
    from .talk import VOICE
    from .usage import Usage

    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    folder = FOLDER / VOICE
    folder.mkdir(parents=True, exist_ok=True)
    missing = [text for text in ALL if not path(text, folder).exists()]
    try:
        groq = Groq(read_key(), usage=Usage())
        for i, text in enumerate(missing):
            if i:
                time.sleep(BETWEEN_S)
            samples, rate = groq.speak(text, VOICE)
            path(text, folder).write_bytes(as_wav(as_samples(samples), rate))
            print(f"{i + 1} of {len(missing)}: {text}", flush=True)
    except GroqError as e:
        raise SystemExit(f"ERROR: {e}. Run it again later: it goes on where it stopped") from e
    print(f"All {len(ALL)} sentences are in {folder}")


if __name__ == "__main__":
    main()
