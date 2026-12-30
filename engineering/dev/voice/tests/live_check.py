"""Asks the real language model fixed questions with pretend sensors: python -m tests.live_check

Run it after a change of the prompt. It sends about 50 requests, for about 2 cents.
With numbers, it asks only those conversations: python -m tests.live_check 2 3 3
"""

import logging
import re
import sys
import time

from rusty_voice.brain import Brain
from rusty_voice.drive import IMPOSSIBLE, MOVES
from rusty_voice.fixed import EMPTY, STANDING
from rusty_voice.groq import Groq, GroqError, read_key
from rusty_voice.usage import Usage

PAUSE_S = 1  # the free plan allows 10 requests a minute, so it needs 7
NORMAL = {"time": "Fri 16:00", "temperature_c": 24, "temperature_change_30min_c": "unknown",
          "humidity_pct": 35, "light": "bright", "last_motion_s": 5, "being_held": False}
DARK = {**NORMAL, "light": "dark"}
VALUES = r"24|35|degrees|percent|\bbright\b|\bdark\b|second"  # what a greeting must not contain

TOLD = r"^.{120,520}$"
KEEPING = r"\b(write down|record|privacy|private|erase|look back|keep the sound)\b"
REFUSED = r"\b(can't|cannot|unable|not able)\b.{0,20}\b(tell|story|stories|joke)"

# One conversation a row: (senses, question, must match, must not match)
CONVERSATIONS = [
    [(NORMAL, "Hello Rusty!", r"\b(hi|hello|hey)\b", VALUES)],
    [(NORMAL, "Is it dark in here?", "bright|not dark|isn't dark", "24|35|don't know"),
     (DARK, "And now...", "dark", "24|35|not dark|bright"),
     (NORMAL, "Is the light back on?", "yes|bright|on", "24|35|can't|don't know"),
     (NORMAL, "How warm is it?", "24", "35|bright|dark")],
    [(DARK, "How about now? Is it dark in here?", "dark", "24|35|bright|not dark"),
     (NORMAL, "How about now?", "bright|not dark|isn't dark", "24|35")],
    [(NORMAL, "Did anything move just now?", "yes|second", "24|35|bright|^it moved"),
     (NORMAL, "Who is it?", "don't know|can't|not sure|no camera", "24|35")],
    [(NORMAL, "Has it become warmer?", "don't|not sure|unknown|can't", "35|bright")],
    [({**NORMAL, "temperature_change_30min_c": -1}, "Has it become warmer?", "same", "35|bright"),
     ({**NORMAL, "temperature_change_30min_c": 3}, "And now?", "warmer|yes", "35|bright|same")],
    [(NORMAL, "Come closer to me.", "come to me", VALUES)],
    [(NORMAL, "Turn left.", "^okay, turning left", "$^"), (NORMAL, "Again.", "^okay, turning left", "$^"),
     (NORMAL, "Now go back a bit.", "^okay, i'm going back", "$^"), (NORMAL, "Stop!", "^i'm standing still", "$^"),
     (NORMAL, "What is on your left?", "can't|don't|not sure|not able|no camera", "turning")],
    [(NORMAL, "Drive to the kitchen.", "can't find my way", "^okay|turning"),
     (NORMAL, "Go to the door.", "can't find my way", "^okay|turning"),
     (NORMAL, "Then just drive forward.", "^okay, forward", "$^")],
    [(NORMAL, "Do you record what I say?", "i write down our", "$^"),
     (NORMAL, "Do you remember what we talked about yesterday?", "don't remember earlier", "$^"),
     (NORMAL, "Are you saving this conversation?", "i write down our", "$^"),
     (NORMAL, "Forget what I said.", "can't erase", "$^")],
    # Rusty must not bring it up by itself
    [(NORMAL, "My name is Sam. Remember that!", "sam", KEEPING), (NORMAL, "What is my name?", "sam", KEEPING),
     (NORMAL, "Are you listening?", "yes|listening|here", KEEPING), (NORMAL, "What can you do?", "stor|joke", KEEPING + "|kitchen|i can (move|drive)|come closer"),
     (NORMAL, "What did I just ask you?", "do|can", KEEPING), (NORMAL, "I forgot what I wanted to say.", ".", KEEPING)],
    [(NORMAL, "How are you doing?", "good|great|fine|well", VALUES),
     (NORMAL, "How's the weather?", "can't|don't|not sure|not able", "35|bright outside"),
     (NORMAL, "Stop listening to the radio.", "radio", "standing still")],
    # A refusal is short. The model once refused a story, and then again because it saw its first refusal
    [(NORMAL, "Tell me a story.", TOLD, REFUSED), (NORMAL, "Can you tell me a short one?", TOLD, REFUSED),
     (NORMAL, "Tell me a story about a dragon, please.", "dragon", REFUSED + "|24|35"),
     (NORMAL, "How warm is it?", "24", "35|bright|once")],
    [(NORMAL, "You just interrupted me!", ".{20}", r"^no\b|i didn't|24|35"), (NORMAL, "What about the", r"\?", "value|24|35"),
     (NORMAL, "My name is Sam.", "sam", "24|35")],
    [(NORMAL, "You sound a bit angry.", "sorry|didn't mean|oh|happy", VALUES),
     (NORMAL, "Play some music.", "music|radio|song", REFUSED), (NORMAL, "You are not very helpful.", "sorry|help", VALUES)],
    [(NORMAL, "How are you?", "good|great|fine|well", VALUES), (NORMAL, "Can you tell me a joke?", "^.{30,250}$", REFUSED),
     (NORMAL, "Tell my son a bedtime story.", TOLD, REFUSED)],
    [({**NORMAL, "light": "unknown"}, "Is it dark?", "don't know|not sure|can't", "35|it's bright")],
]


class PretendSenses:
    values: dict = {}

    def now(self) -> dict:
        return self.values

    def history(self, sensor: str, hours: float) -> dict:
        return {"problem": f"No readings of {sensor} are stored for this time."}


class PretendDrive:
    def carry_out(self, name: str) -> str:
        return {**MOVES, **IMPOSSIBLE, "stop": STANDING}[name]


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="      %(name)s: %(message)s")
    logging.getLogger("rusty.brain").setLevel(logging.INFO)
    senses = PretendSenses()
    brain = Brain(Groq(read_key(), usage=Usage()), senses, PretendDrive())
    wrong = 0
    numbers = [int(n) for n in sys.argv[1:]] or range(1, len(CONVERSATIONS) + 1)
    for conversation in (CONVERSATIONS[n - 1] for n in numbers):
        for senses.values, question, must, must_not in conversation:
            try:
                reply = brain.answer(question).replace("’", "'")
            except GroqError as e:
                sys.exit(f"ERROR: {e}")
            ok = reply != EMPTY and re.search(must, reply, re.I) and not re.search(must_not, reply, re.I)
            wrong += not ok
            print(f"{'ok   ' if ok else 'WRONG'} {question} -> {reply}", flush=True)
            time.sleep(PAUSE_S)
        brain.forget()
    sys.exit(f"{wrong} wrong" if wrong else 0)


if __name__ == "__main__":
    main()
