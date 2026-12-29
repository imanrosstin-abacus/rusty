"""Talk with Rusty: python -m rusty_voice.talk

Idle, wake word, listening, thinking, speaking, and listening again. While Rusty speaks, it listens
only for the wake word and "wait wait wait", because it would hear itself.
"""

from __future__ import annotations

import argparse
import logging
import random
import re
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, nullcontext

import numpy as np

from . import fixed
from .awake import Awake
from .brain import Brain
from .conversation_log import PERSON, RUSTY
from .drive import Drive
from .echo import EchoCanceller
from .groq import Groq, GroqError, read_key
from .microphone import RATE, Microphone, MicrophoneError, record_sentence, speech_detector
from .news import News, until
from .senses import Senses
from .speech import Speaker, Synthesize, chime, loudspeaker, piper, with_fixed
from .usage import Usage
from .wake import WakeWord, interruption, wake_name, wake_word

log = logging.getLogger("rusty.talk")

VOICE = "autumn"  # chosen by the user
MAX_TURNS = 20
MAX_S = 5 * 60
MAX_UNCLEAR = 3  # sounds in a row without words, such as other people talking. Each one costs a request
ECHO_S = 0.2  # the room is not silent at once after Rusty spoke
WAKE_WORD = re.compile(
    r"^\W*((hey|hi|hay)\W+)?(jarvis|rusty)\b\W*|^\W*(wait\b\W*){2,}|^\W*wait\W*$", re.IGNORECASE)

# Only as the whole sentence, so that "stop listening to the radio" is a normal sentence
GOODBYE = re.compile(
    r"((ok|okay|alright|all right|thanks|thank you|well|no|please|you can) )*"
    r"(stop listening|(that was|that's|that is|that will be|that'll be) (all|it)|(good ?)?bye( bye)?|good night"
    r"|see you( later| soon| tomorrow)?|(i'm|i am|we're|we are) done)"
    r"( (rusty|jarvis|thanks|thank you|for now|now|for today|please))*")


# What someone says to Rusty, and the eyes that it answers with
MOODS = {
    "in-love": re.compile(r"\b((?<!don't )(?<!not )love (you|rusty)|(?<!no )(thanks|thank you)"
                          r"|you('re| are) (so |very |really |such a )*(sweet|cute|adorable|lovely|sweetheart|my friend))\b"),
    "dazzled": re.compile(r"\b((good|great|nice|amazing|awesome|excellent|fantastic) (job|work|boy|girl|robot|one)|well done"
                          r"|(?<!not )(amazing|awesome|incredible|brilliant|fantastic)"
                          r"|you('re| are) (so |very |really )*(smart|clever|cool|funny|great|the best))\b"),
}


def mood(text: str) -> str:
    words = text.lower().replace("\u2019", "'")
    return next((face for face, said in MOODS.items() if said.search(words)), "talking")


def is_goodbye(text: str) -> bool:
    words = re.sub(r"[^a-z' ]", " ", text.lower().replace("\u2019", "'"))
    return bool(GOODBYE.fullmatch(" ".join(words.split())))


def without_wake_word(text: str) -> str:
    """The recording can begin with the end of the wake word, or of "wait wait wait"."""
    return WAKE_WORD.sub("", text)


class Conversation:
    """`listen` returns the samples of one sentence, or None after a silence. `note` gets who said what."""

    def __init__(self, listen: Callable, transcribe: Callable, brain, say: Callable,
                 clock: Callable[[], float] = time.monotonic, note: Callable[[str, str], None] = lambda who, text: None,
                 face: Callable[..., None] = lambda face, then=None: None):
        self._listen = listen
        self._transcribe = transcribe
        self._brain = brain
        self._say = say
        self._clock = clock
        self._note = note
        self._face = face

    def hold(self) -> str:
        """Returns why it ended. Afterwards nothing of it is remembered."""
        started = self._clock()
        try:
            unclear = 0
            for _ in range(MAX_TURNS):
                if self._clock() - started >= MAX_S:
                    break
                self._face("listening")
                samples = self._listen()
                if samples is None:
                    return "silence"
                heard = self._clock()
                self._face("thinking")
                text = without_wake_word(self._transcribe(samples))
                if not text:
                    unclear += 1
                    log.info("no words in %.1f s of sound, loudness %.0f", len(samples) / RATE, _loudness(samples))
                    if unclear == MAX_UNCLEAR:
                        return "no words"
                    continue
                unclear = 0
                self._note(PERSON, text)
                if is_goodbye(text):
                    self._note(RUSTY, fixed.BYE)
                    self._face("happy")
                    self._say(fixed.BYE)
                    return "goodbye"
                understood = self._clock()
                reply = self._brain.answer(text)
                thought = self._clock()
                self._note(RUSTY, reply)
                self._face("thinking", then=mood(text))
                sound = self._say(reply) or 0.0
                log.info("delay: text %.2f s, answer %.2f s, voice %.2f s",
                         understood - heard, thought - understood, sound)
            self._note(RUSTY, fixed.BREAK)
            self._face("happy")
            self._say(fixed.BREAK)
            return "limit"
        except GroqError as e:
            log.warning("%s", e)
            self._note(RUSTY, e.spoken)
            self._face("sad")
            self._say(e.spoken)
            return "error"
        finally:
            self._brain.forget()


def _loudness(samples: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.asarray(samples, float) ** 2)))


def say_unless_interrupted(text: str, speaker: Speaker, microphone, word: WakeWord,
                           echo: EchoCanceller | None = None, stop: Callable[[], None] = lambda: None,
                           moves: Callable[[], float] = lambda: 0.0) -> float | None:
    """Speaks, and stops when the word is heard. Afterwards the microphone starts fresh.

    `stop` is called once when the word is heard. `moves` gives the seconds that Rusty still drives: it listens for
    the word until then.
    """
    finished = threading.Event()
    interrupted = threading.Event()

    def listen() -> None:
        while not finished.is_set():
            frame = microphone.next(timeout=0.1)
            if frame is not None and echo:
                frame = echo.clean(frame, microphone.position, microphone.started)
            if not interrupted.is_set() and frame is not None and word.heard(frame):
                interrupted.set()
                stop()
            if interrupted.is_set():
                speaker.interrupt()  # again and again, in case the next sentence was just starting

    word.reset()
    microphone.clear()
    listener = threading.Thread(target=listen, name="interruption", daemon=True)
    listener.start()
    try:
        delay = speaker.say(text)
        interrupted.wait(moves())
    finally:
        finished.set()
        listener.join()
    if interrupted.is_set():
        print("(interrupted)", flush=True)
        chime(wait=False)
    else:
        time.sleep(ECHO_S)
    microphone.clear()
    return delay


def watch(frames: Iterator[np.ndarray], word: WakeWord, stop: Callable[[], None]) -> Iterator[np.ndarray]:
    """Passes the sound on, and calls `stop` when the word is in it. For the time in which Rusty records a sentence."""
    word.reset()
    for frame in frames:
        if word.heard(frame):
            stop()
        yield frame


def run(groq: Groq, voice: Synthesize, note: Callable[[str, str], None] = lambda who, text: None,
        session: AbstractContextManager = nullcontext(), alive: Callable[[], None] = lambda: None,
        can_mute: bool = False) -> None:
    """Never returns. `note` gets who said what, and `session` is entered for each conversation. Raises MicrophoneError when the microphone is missing or stops."""
    word, stop_word = wake_word(), interruption()
    awake, news, drive = Awake(), News(), Drive()

    def play(*sound) -> None:
        awake.speaks()
        loudspeaker(*sound)

    score, speaker = speech_detector(), Speaker(voice, play)
    loudspeaker.open()
    with Microphone(alive, can_mute) as microphone:
        echo = EchoCanceller(loudspeaker.played)

        def say(text: str) -> float | None:
            stop = stop_word(text)
            delay = say_unless_interrupted(text, speaker, microphone, stop, echo, drive.stop, drive.remaining)
            if stop.was_heard:
                awake.show("interrupted")
            return delay

        def speak_first() -> bool:
            """Says a sentence about what just happened. True if someone interrupted it, and so wants to talk."""
            if not (texts := fixed.EVENTS.get(news.take())):
                return False
            text = random.choice(texts)
            note(RUSTY, text)
            stop = stop_word(text)
            try:
                say_unless_interrupted(text, speaker, microphone, stop, echo, drive.stop)
            except GroqError as e:  # its sound was never made
                log.warning("%s", e)
            return stop.was_heard

        conversation = Conversation(
            lambda: record_sentence(watch(microphone.frames(), stop_word(""), drive.stop), score),
            lambda samples: groq.transcribe(samples, RATE), Brain(groq, Senses(), drive), say,
            note=note, face=awake.show)
        print(f'\nSay "{wake_name()}". Stop with Ctrl+C.', flush=True)
        while True:
            if word.wait(until(news.waiting, microphone.frames())):
                drive.stop()  # someone may be driving with the control page
                chime(wait=False)  # a question in the same breath is still heard
            elif not speak_first():
                continue
            print("(listening)", flush=True)
            if groq.usage:
                groq.usage.new_conversation()
            with awake, session:
                log.info("conversation ended: %s", conversation.hold())
            chime(low=True)
            microphone.clear()
            print("(idle)", flush=True)


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(name)s: %(message)s")
    logging.getLogger("rusty").setLevel(logging.INFO)
    try:
        groq = Groq(read_key(), usage=Usage())
        run(groq, with_fixed(groq.voice(VOICE, backup=piper()), fixed.FOLDER / VOICE),
            note=lambda who, text: print(f"{who}: {text}", flush=True))
    except (MicrophoneError, GroqError) as e:
        raise SystemExit(f"ERROR: {e}") from e
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
