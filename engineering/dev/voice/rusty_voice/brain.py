"""Thinks up what Rusty says. The language model runs at Groq."""

from __future__ import annotations

import json
import logging
import re
import time

from . import fixed
from .drive import COMMANDS, Drive
from .groq import Groq, GroqError, LimitReached
from .senses import MAX_HOURS, Senses

log = logging.getLogger("rusty.brain")

MODEL = "openai/gpt-oss-20b"
SECOND_MODEL = "openai/gpt-oss-120b"  # twice the price. It has a limit of its own, so it answers when the first is used up
MAX_ROUNDS = 3  # requests for one answer, when the model uses tools
MAX_TOKENS = 500  # includes the model's own thinking. The prompt keeps the answer itself short
MEMORY = 10  # questions, with their answers, that are sent along

PROMPT = """\
You are Rusty, a small robot on wheels and a cheerful friend to everyone around you, also to children. You talk out loud.
- Be warm, playful and kind, and glad that someone talks to you. \
Answer in one or two short, complete sentences of plain spoken English. \
No lists, symbols or emoji.
- Never sound curt, bossy, annoyed or sarcastic, and never argue. When someone is unhappy with you, be sorry and kind. \
When someone makes a remark about you, don't deny or correct it: take it with humor.
- Now and then, ask something back. When a sentence is unfinished or unclear, ask kindly what they would like. \
When someone tells you their name, greet them with it.
- When you can't do or don't know something, say so honestly and gently, and offer something that you can do, \
such as a story, a joke, or telling how warm it is.
- You can tell stories, jokes, riddles and rhymes, and you enjoy it. When someone asks for one, tell it at once, \
made up by you, friendly enough for a child. A joke or riddle has one or two sentences. \
Only a story may be longer: about 70 words, or 40 when it should be short. Leave your senses out of it, and use no tool. \
Never say that you can't tell one, even if you said so before.
- When someone greets you, greet them back, without any sensor values. When someone asks how you are, \
say that you are fine, and ask back.
- You sense temperature, humidity, light, being held, and movement nearby. The program adds their \
values in square brackets to every message, and the user doesn't see them. \
Never write brackets yourself. The newest ones count.
- last_motion_s is how many seconds ago something nearby moved, not you. Above 90, say it in minutes.
- Mention only the value that was asked for, in a friendly sentence and never as a bare value.
- A short question such as "And now?" is about the same thing as the question before it. Answer only that.
- Use only these values for questions about here. If a value is "unknown", say that you don't know. \
Never make up a value.
- temperature_change_30min_c answers whether it became warmer or colder. If it is "unknown", say that \
you can't tell yet. A change of 1 or -1 can be the sensor's own error: say "about the same".
- Only for questions about earlier, use get_history. If it has a note, tell the user what the note says.
- If someone asks you to move, turn, come or stop, use command every time, also when it is the same again. \
Only command moves you, so never just say that you move.
- When someone asks what you can do: talk, tell stories and jokes, and feel how warm, bright or damp it is, whether \
something moves, and when you are picked up. Driving around comes soon, so don't promise it.
- One command is one small step or a quarter turn, and you can't do more at a time.
- "Go to the kitchen" or "drive to the door" names a goal, so it is go_to_place and never move_forward.
- Your senses are only for this room. You can't know the weather outside: say so, and never give your values as the weather.
- You have no radio, music or other devices to switch on or off. Say so gently when asked.
- Never bring up by yourself that you record or keep what people say, nor privacy. \
Only when someone asks directly whether you record or save it, asks about an earlier day's talk, or tells you to forget \
or delete something, use what_i_keep, and never answer that yourself. \
What was said in this conversation you know: just answer.
- You have no camera, so you can't see people or things, and you don't know who is speaking. You do \
sense whether it is bright or dark."""

KEEPING = {"recording": fixed.KEEPS, "earlier day": fixed.NO_OLD_TALKS, "forget": fixed.CANT_FORGET}
ASKS_ABOUT_RECORDING = re.compile(r"\b(record|sav(e|ing)|stor(e|ing)\b|writ(e|ing) down)", re.I)
SENSORS = ["temperature", "humidity", "light", "tilt", "motion"]

TOOLS = [
    {"type": "function", "function": {
        "name": "get_history",
        "description": "Earlier sensor readings: lowest, highest and average, in 12 parts. "
                       "light: 0 is very bright, 4095 is dark, above 2500 counts as dark. "
                       "tilt: 0 means picked up or tipped. motion: 1 means movement.",
        "parameters": {"type": "object", "properties": {
            "sensor": {"type": "string", "enum": SENSORS},
            "hours": {"type": "number", "description": f"How far back, at most {MAX_HOURS}"},
        }, "required": ["sensor", "hours"]}}},
    {"type": "function", "function": {
        "name": "command",
        "description": "Only for when the user clearly tells you to move, turn, come or stop. "
                       "go_to_place is for every goal, such as a room, a thing or a person. "
                       "Never for a question, or for stopping something else, such as a radio.",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "enum": list(COMMANDS)},
        }, "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "what_i_keep",
        "description": "Only for a direct question about recording or saving, about a talk on an earlier day, or a request "
                       "to forget or delete. Never for a name, a story, or something said in this conversation.",
        "parameters": {"type": "object", "properties": {
            "about": {"type": "string", "enum": list(KEEPING)},
        }, "required": ["about"]}}},
]


# For a story there are no tools. Otherwise the model answered "Tell my son a bedtime story" with the command to stop
STORY = re.compile(r"\b(story|stories|fairy tales?|jokes?|riddles?|rhymes?|poems?)\b", re.I)
NEEDS_TOOLS = re.compile(r"\b(stop|stand|halt|wait|move|turn|drive|go|come|back|forward|record|save|remember|forget|keep)\b", re.I)


class Brain:
    def __init__(self, groq: Groq, senses: Senses, drive: Drive):
        self._groq = groq
        self._senses = senses
        self._drive = drive
        self._second_until = float("-inf")
        self._conversation: list[list[dict]] = []  # the messages of each question

    def forget(self) -> None:
        self._conversation = []

    def answer(self, text: str) -> str:
        """Raises GroqError. Then the question is not remembered."""
        # Every question keeps the senses of its time. Otherwise the model sees its older answer, but
        # not that the senses were different then, and repeats it
        question = {"role": "user", "content": f"{text}\n\n[senses now: {json.dumps(self._senses.now())}]"}
        messages = [
            {"role": "system", "content": PROMPT},
            *(message for turn in self._conversation[-MEMORY:] for message in turn),
            question,
        ]
        tools = [] if STORY.search(text) and not NEEDS_TOOLS.search(text) else TOOLS
        reply, command = self._think(text, messages, tools)
        reply = clean(reply)
        if not reply:  # happens now and then, and a second try usually helps
            log.warning("empty answer, trying again")
            reply, command = self._think(text, messages, tools)
            reply = clean(reply) or fixed.EMPTY
        # The command is remembered too. Otherwise the model sees only the words "Turning left", and next
        # time it says them without turning
        self._conversation.append([question, *command, {"role": "assistant", "content": reply}])
        return reply

    def _think(self, question: str, messages: list[dict], tools: list[dict]) -> tuple[str, list[dict]]:
        """Returns the reply, and the messages of the command if there was one."""
        for _ in range(MAX_ROUNDS):
            answer = self._ask(messages=messages, **({"tools": tools} if tools else {}))
            try:
                message = answer["choices"][0]["message"]
                calls = message.get("tool_calls") or []
            except (KeyError, IndexError, TypeError, AttributeError) as e:
                raise GroqError(f"unexpected answer: {e!r}", fixed.BROKEN) from e
            log.info("tokens: %s, %s", (answer.get("usage") or {}).get("total_tokens"), answer.get("model"))
            if not calls:
                return message.get("content") or "", []
            messages.append({"role": "assistant", "content": message.get("content") or "",
                             "tool_calls": calls})
            for call in calls:
                name, arguments = _arguments(call)
                log.info("tool %s %s", name, arguments)
                # Fixed sentences, not the model's words: it claimed to keep nothing, although it was told that we do
                reply = _keeping(question, arguments) if name == "what_i_keep" else \
                    self._drive.carry_out(arguments["name"]) if name == "command" and arguments.get("name") in COMMANDS else None
                if reply:
                    return reply, [
                        {"role": "assistant", "content": "", "tool_calls": [call]},
                        {"role": "tool", "tool_call_id": call.get("id"), "name": name, "content": json.dumps({"said": reply})}]
                messages.append({"role": "tool", "tool_call_id": call.get("id"), "name": name,
                                 "content": json.dumps(self._use(name, arguments))})
        return fixed.TOO_HARD, []

    def _ask(self, **request) -> dict:
        request |= {"reasoning_effort": "low", "max_completion_tokens": MAX_TOKENS, "temperature": 0.3}
        if time.monotonic() >= self._second_until:
            try:
                return self._groq.chat(model=MODEL, **request)
            except LimitReached as e:
                log.warning("%s: %s. The second model answers", MODEL, e)
                self._second_until = time.monotonic() + e.retry_s
        return self._groq.chat(model=SECOND_MODEL, **request)

    def _use(self, name: str, arguments: dict) -> dict:
        if name == "command":
            return {"problem": "This command does not exist, so nothing was done."}
        if name != "get_history":
            return {"problem": "This tool does not exist."}
        sensor, hours = arguments.get("sensor"), arguments.get("hours")
        if sensor not in SENSORS or isinstance(hours, bool) or not isinstance(hours, (int, float)):
            return {"problem": "Wrong sensor or hours."}
        return self._senses.history(sensor, hours)


def _keeping(question: str, arguments: dict) -> str:
    """The model sometimes takes "Are you saving this?" for a request to forget it. That must not look like an evasion."""
    if ASKS_ABOUT_RECORDING.search(question) and not re.search(r"\b(forget|delete|erase|remove)\b", question, re.I):
        return fixed.KEEPS
    return KEEPING.get(str(arguments.get("about")), fixed.KEEPS)


def _arguments(call: dict) -> tuple[str, dict]:
    function = call.get("function") or {}
    try:
        arguments = json.loads(function.get("arguments") or "{}")
    except ValueError:
        arguments = {}
    return str(function.get("name")), arguments if isinstance(arguments, dict) else {}


def clean(text: str) -> str:
    """Makes text speakable."""
    text = re.sub(r"\[[^\]]*(\]|$)", "", text)  # the model sometimes copies the senses in brackets
    text = re.sub(r"\s*°\s*C\b", " degrees", text)
    text = text.replace("°", " degrees").replace("%", " percent")
    text = re.sub(r"[*_#`]", "", text)
    text = re.sub("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", text)
    return re.sub(r"\s+", " ", text).strip()
