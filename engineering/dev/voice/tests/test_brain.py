import json

import httpx
import pytest

from rusty_voice.brain import MEMORY, MODEL, SECOND_MODEL, Brain, clean
from rusty_voice.drive import COMMANDS
from rusty_voice.fixed import CANT_FORGET, EMPTY, KEEPS, NO_OLD_TALKS
from rusty_voice.groq import Groq, GroqError


class FakeSenses:
    asked = None

    def now(self):
        return {"light": "dark"}

    def history(self, sensor, hours):
        self.asked = (sensor, hours)
        return {"lowest": 17}


class FakeDrive:
    def __init__(self):
        self.done = []

    def carry_out(self, name):
        self.done.append(name)
        return f"Doing {len(name)}."  # some sentence


def text(content):
    return {"choices": [{"message": {"role": "assistant", "content": content}}]}


def tool(name, arguments):
    return {"choices": [{"message": {"role": "assistant", "content": None, "tool_calls": [
        {"id": "c1", "type": "function", "function": {"name": name, "arguments": arguments}}]}}]}


@pytest.fixture
def make():
    def brain(*answers):
        answers, requests = list(answers), []

        def handle(request):
            requests.append(json.loads(request.content))
            answer = answers.pop(0) if len(answers) > 1 else answers[0]
            return httpx.Response(200, json=answer) if isinstance(answer, dict) else answer

        senses = FakeSenses()
        return Brain(Groq("k", httpx.MockTransport(handle)), senses, FakeDrive()), requests, senses
    return brain


def test_question_with_senses(make):
    brain, requests, _ = make(text("Yes, it is dark."))
    assert brain.answer("Is it dark?") == "Yes, it is dark."
    messages = requests[0]["messages"]
    assert '"light": "dark"' in messages[-1]["content"] and messages[-1]["content"].startswith("Is it dark?")


def test_remembers_until_told_to_forget(make):
    brain, requests, _ = make(text("Hello."))
    brain.answer("one")
    brain.answer("two")
    said = [m["content"] for m in requests[1]["messages"][1:]]
    assert [s.split("\n")[0] for s in said] == ["one", "Hello.", "two"]
    assert '"dark"' in said[0] and '"dark"' in said[2]  # each question with the senses of its time
    brain.forget()
    brain.answer("three")
    assert len(requests[2]["messages"]) == 2 and "three" in requests[2]["messages"][1]["content"]


def test_history(make):
    brain, requests, senses = make(
        tool("get_history", '{"sensor": "temperature", "hours": 12}'), text("It was 17 degrees."))
    assert brain.answer("Was it colder last night?") == "It was 17 degrees."
    assert senses.asked == ("temperature", 12)
    assert requests[1]["messages"][-1] == {
        "role": "tool", "tool_call_id": "c1", "name": "get_history", "content": '{"lowest": 17}'}


@pytest.mark.parametrize("name", COMMANDS)
def test_command_is_carried_out(make, name):
    brain, requests, _ = make(tool("command", json.dumps({"name": name})), text("Hi."))
    assert brain.answer("go") == f"Doing {len(name)}." and brain._drive.done == [name]
    assert len(requests) == 1
    brain.answer("next")
    assert [m["role"] for m in requests[1]["messages"]] == ["system", "user", "assistant", "tool", "assistant", "user"]


def test_two_commands_at_once_are_one_movement(make):
    both = tool("command", '{"name": "turn_left"}')
    both["choices"][0]["message"]["tool_calls"] *= 2
    brain, _, _ = make(both)
    brain.answer("left, left")
    assert brain._drive.done == ["turn_left"]


def test_an_old_command_is_forgotten_as_a_whole(make):
    brain, requests, _ = make(tool("command", '{"name": "stop"}'))
    for _ in range(MEMORY + 3):
        brain.answer("stop")
    assert [m["role"] for m in requests[-1]["messages"][:2]] == ["system", "user"]
    assert len(requests[-1]["messages"]) == 1 + 4 * MEMORY + 1


@pytest.mark.parametrize("name, arguments", [
    ("command", '{"name": "explode"}'), ("command", "{}"), ("open_door", "{}"),
    ("get_history", '{"sensor": "camera", "hours": 1}'), ("get_history", "not json"),
    ("get_history", '{"sensor": "light", "hours": "many"}'), ("get_history", "[1]"),
])
def test_what_is_not_on_the_list_is_refused(make, name, arguments):
    brain, requests, senses = make(tool(name, arguments), text("I can't do that."))
    assert brain.answer("x") == "I can't do that."
    assert "problem" in requests[1]["messages"][-1]["content"]
    assert senses.asked is None and brain._drive.done == []


def test_endless_tools_end(make):
    brain, requests, _ = make(tool("get_history", '{"sensor": "light", "hours": 1}'))
    assert "too complicated" in brain.answer("x")
    assert len(requests) == 3


def test_failure_is_not_remembered(make):
    brain, requests, _ = make(httpx.Response(500), text("Hi."))
    with pytest.raises(GroqError):
        brain.answer("lost")
    brain.answer("next")
    assert "lost" not in json.dumps(requests[1])


@pytest.mark.parametrize("strange", [{}, {"choices": []}, {"choices": [{}]}, {"choices": None}])
def test_strange_answers(make, strange):
    with pytest.raises(GroqError):
        make(strange)[0].answer("x")


def test_empty_answer_is_tried_again(make):
    assert make(text(None), text("Hi."))[0].answer("x") == "Hi."
    brain, requests, _ = make(text(None))
    assert brain.answer("x") == EMPTY and len(requests) == 2


def test_clean():
    assert clean("**24 °C** and 36% 😀\n- ok_") == "24 degrees and 36 percent - ok"
    assert clean("It is dark. [light: dark]") == clean("It is dark. [light") == "It is dark."


@pytest.mark.parametrize("arguments, reply", [
    ('{"about": "recording"}', KEEPS), ('{"about": "earlier day"}', NO_OLD_TALKS), ('{"about": "forget"}', CANT_FORGET),
    ("{}", KEEPS), ('{"about": ["x"]}', KEEPS)])
def test_says_what_it_keeps_in_our_own_words(make, arguments, reply):
    brain, requests, _ = make(tool("what_i_keep", arguments))
    assert brain.answer("Do you record me?") == reply and len(requests) == 1 and brain._drive.done == []


@pytest.mark.parametrize("question, tools", [
    ("Tell my son a bedtime story.", False), ("Do you know a joke?", False),
    ("Stop the story.", True), ("Go back and tell me a joke.", True), ("Do you remember the story?", True),
    ("Is it dark?", True)])
def test_no_tools_for_a_story(make, question, tools):
    brain, requests, _ = make(text("Once upon a time."))
    brain.answer(question)
    assert ("tools" in requests[0]) == tools


def test_second_model_when_the_first_is_used_up(make, monkeypatch):
    now = [100.0]
    monkeypatch.setattr("rusty_voice.brain.time.monotonic", lambda: now[0])
    used_up = httpx.Response(429, headers={"retry-after": "864"})
    brain, requests, _ = make(used_up, text("One."), text("Two."), text("Three."), used_up)
    for reply in ("One.", "Two."):
        assert brain.answer("Hello?") == reply
    now[0] += 865
    assert brain.answer("Hello?") == "Three."
    assert [r["model"] for r in requests] == [MODEL, SECOND_MODEL, SECOND_MODEL, MODEL]
    with pytest.raises(GroqError, match="limit reached"):  # both
        brain.answer("Hello?")
    assert [r["model"] for r in requests[4:]] == [MODEL, SECOND_MODEL]


@pytest.mark.parametrize("question, reply", [
    ("Are you saving this conversation?", KEEPS), ("Are you recording?", KEEPS), ("Do you store that?", KEEPS),
    ("Delete the recording.", CANT_FORGET), ("Forget it.", CANT_FORGET), ("Forget that story.", CANT_FORGET)])
def test_never_evades_the_question_about_recording(make, question, reply):
    brain, _, _ = make(tool("what_i_keep", '{"about": "forget"}'))
    assert brain.answer(question) == reply
