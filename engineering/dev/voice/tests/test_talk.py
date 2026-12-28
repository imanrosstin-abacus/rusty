import threading
import time

import numpy as np
import pytest

from rusty_voice import talk
from rusty_voice.groq import GroqError
from rusty_voice.speech import Speaker
from rusty_voice.fixed import BYE
from rusty_voice.talk import mood, Conversation, is_goodbye, without_wake_word
from rusty_voice.wake import WakeWord


class FakeBrain:
    def __init__(self):
        self.asked, self.forgotten = [], 0

    def answer(self, text):
        self.asked.append(text)
        if text == "fail":
            raise GroqError("x", "I have no internet.")
        return f"re {text}"

    def forget(self):
        self.forgotten += 1


@pytest.fixture
def run():
    def run(sentences, turn_s=1):
        """Each sentence is what the microphone gives. None is a silence."""
        sentences, texts, said, brain, now = iter(sentences), [], [], FakeBrain(), [0.0]

        def listen():
            now[0] += turn_s
            sentence = next(sentences)
            texts.append(sentence)
            return None if sentence is None else np.zeros(9)

        def transcribe(_):
            return texts[-1]

        why = Conversation(listen, transcribe, brain, said.append, lambda: now[0]).hold()
        assert brain.forgotten == 1
        return why, brain.asked, said
    return run


def test_the_eyes_follow_the_conversation():
    did, sentences = [], iter([np.zeros(9), np.zeros(9), np.zeros(9)])
    said = iter(["how are you?", "I love you, Rusty!", "goodbye"])

    def face(name, then=None):
        did.append(f"{name}, then {then}" if then else name)

    Conversation(lambda: next(sentences), lambda _: next(said), FakeBrain(), lambda text: did.append("says"), face=face).hold()
    assert did == ["listening", "thinking", "thinking, then talking", "says",
                   "listening", "thinking", "thinking, then in-love", "says",
                   "listening", "thinking", "happy", "says"]


@pytest.mark.parametrize("text, face", [
    ("Thank you so much.", "in-love"), ("You\u2019re so cute!", "in-love"), ("Do you love me?", "talking"),
    ("No thanks.", "talking"), ("I don't love you.", "talking"), ("Good job, Rusty!", "dazzled"), ("That was amazing.", "dazzled"),
    ("You're really smart.", "dazzled"), ("That's not amazing.", "talking"), ("What is love?", "talking"), ("Is it dark?", "talking"),
])
def test_moods(text, face):
    assert mood(text) == face


def test_several_turns_until_silence(run):
    assert run(["one", "two", None]) == ("silence", ["one", "two"], ["re one", "re two"])


def test_noise_and_the_wake_word_are_not_questions(run):
    why, asked, said = run(["", "Hey Jarvis.", "Hey, Jarvis, is it dark?", None])
    assert (why, asked) == ("silence", ["is it dark?"])


def test_stops_after_sounds_without_words(run):
    assert run(["", "", "one", "", "", "", "more"])[:2] == ("no words", ["one"])


def test_turn_limit(run):
    why, asked, said = run(["x"] * 100)
    assert why == "limit" and len(asked) == talk.MAX_TURNS and "break" in said[-1]


def test_time_limit(run):
    why, asked, said = run(["x"] * 100, turn_s=60)
    assert why == "limit" and len(asked) == 5 and "break" in said[-1]


@pytest.mark.parametrize("text", [
    "Stop listening.", "That was all.", "Goodbye!", "Good bye, Rusty.", "Okay, that\u2019s all, thank you.",
    "Thanks, bye.", "Bye-bye.", "See you later!", "Stop listening, Rusty.",
    "You can stop listening now.", "Thank you, that was all for today.", "See you tomorrow.", "Good night."])
def test_goodbye_ends_it_and_is_not_sent_on(run, text):
    assert run(["hi", text, "more"]) == ("goodbye", ["hi"], ["re hi", BYE])


@pytest.mark.parametrize("text", [
    "Stop listening to the radio.", "Stop.", "Is that all?", "Was that all the rain today?",
    "How do you say goodbye in French?", "Thank you.", "That was all wrong."])
def test_not_a_goodbye(text):
    assert not is_goodbye(text)


def test_error_is_spoken_and_ends_it(run):
    assert run(["fail", "more"]) == ("error", ["fail"], ["I have no internet."])


@pytest.mark.parametrize("text, rest", [
    ("Jarvis, hello", "hello"), ("Hey Rusty, is it dark?", "is it dark?"),
    ("Wait, wait, wait. That was all.", "That was all."), ("Wait.", ""),
    ("Wait for me here.", "Wait for me here."), ("hey jarvis", ""), ("Hey, how are you?", "Hey, how are you?"),
    ("Who is Jarvis?", "Who is Jarvis?")])
def test_without_wake_word(text, rest):
    assert without_wake_word(text) == rest


class FakeMicrophone:
    def __init__(self, frames):
        self.waiting, self.cleared = list(frames), 0

    def next(self, timeout):
        time.sleep(0.005)
        return self.waiting.pop(0) if self.waiting else None

    def clear(self):
        self.cleared += 1


@pytest.mark.parametrize("scores, sentences", [([0.1] * 5, 3), ([0.1, 0.1, 0.9], 1)])
def test_interruption(monkeypatch, scores, sentences):
    monkeypatch.setattr(talk, "chime", lambda **k: None)
    started, silent = [], threading.Event()

    def play(samples, rate):
        started.append(samples)
        silent.wait(0.1)

    speaker = Speaker(lambda text: [(s, 1) for s in text.split()], play, silent.set, lambda: None)
    microphone = FakeMicrophone(scores)
    talk_word = WakeWord(lambda score: score)
    delay = talk.say_unless_interrupted("a b c", speaker, microphone, talk_word)
    assert talk_word.peak == max(scores)
    assert len(started) == sentences and delay is not None and microphone.cleared == 2
    silent.clear()
    speaker.say("d")
    assert started[-1] == "d"  # it can speak again


def interrupted_while_moving(monkeypatch, scores, moves_s):
    """Returns how often the wheels were stopped, and how long it took. The text itself takes no time."""
    monkeypatch.setattr(talk, "chime", lambda **k: None)
    monkeypatch.setattr(talk, "ECHO_S", 0)
    stops, speaker = [], Speaker(lambda text: [(text, 1)], lambda *_: None, lambda: None, lambda: None)
    started = time.monotonic()
    talk.say_unless_interrupted("a", speaker, FakeMicrophone(scores), WakeWord(lambda score: score),
                                stop=lambda: stops.append(1), moves=lambda: moves_s)
    return len(stops), time.monotonic() - started


def test_the_word_stops_a_movement_after_the_sentence(monkeypatch):
    stops, took = interrupted_while_moving(monkeypatch, [0.1] * 20 + [0.9] * 5, 5)
    assert stops == 1 and took < 2


def test_listens_until_the_movement_is_over(monkeypatch):
    stops, took = interrupted_while_moving(monkeypatch, [0.1] * 5, 0.3)
    assert stops == 0 and took >= 0.3


def test_the_word_stops_the_wheels_while_rusty_listens():
    stops = []
    assert list(talk.watch(iter([0.1, 0.9, 0.2]), WakeWord(lambda score: score), lambda: stops.append(1))) == [0.1, 0.9, 0.2]
    assert stops == [1]


def test_every_word_is_noted():
    said, noted = iter(["hi", "", "fail"]), []
    Conversation(lambda: np.zeros(9), lambda _: next(said), FakeBrain(), lambda text: None,
                 note=lambda who, text: noted.append((who, text))).hold()
    assert noted == [("person", "hi"), ("rusty", "re hi"), ("person", "fail"), ("rusty", "I have no internet.")]
