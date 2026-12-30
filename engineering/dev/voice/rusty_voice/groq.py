"""Sends requests to Groq. The key comes from ~/.config/rusty/env, and is never logged."""

from __future__ import annotations

import io
import logging
import re
import textwrap
import time
import wave
from collections.abc import Iterator
from pathlib import Path

import httpx
import numpy as np

from . import fixed
from .settings import KEY_FILE, read_setting
from .speech import Synthesize, from_wav
from .usage import Usage

log = logging.getLogger("rusty.groq")

URL = "https://api.groq.com/openai/v1"
SPEECH_MODEL = "whisper-large-v3-turbo"
VOICE_MODEL = "canopylabs/orpheus-v1-english"
VOICES = ("autumn", "diana", "hannah", "austin", "daniel", "troy")  # the user chose autumn
TONE = "[playful] "  # tells the voice how to speak, and is not spoken. "cheerful" measured as flat as none: console.groq.com/docs/text-to-speech/orpheus
MAX_CHARACTERS = 200 - len(TONE)  # of the text in one request for speech
FIRST_CHARACTERS = 100  # a short sentence took about 0.8 s, and 190 took 2 to 2.7 s. So Rusty starts with a short piece
KINDS = {"/audio/transcriptions": "hear", "/chat/completions": "think", "/audio/speech": "speak"}
NAMES = "A conversation with Rusty."  # so that Whisper spells the name right
VOICE_REST_S = 30  # after a failure, the backup speaks at once instead of after another long wait
NO_SPEECH = 0.6  # Whisper invents text for noise. Above this, there was probably no speech


class GroqError(Exception):
    """`spoken` is what Rusty says about it."""

    def __init__(self, message: str, spoken: str):
        super().__init__(message)
        self.spoken = spoken


class LimitReached(GroqError):
    """Groq's own limit for one model. The others may still answer."""

    def __init__(self, message: str, spoken: str, retry_s: float):
        super().__init__(message, spoken)
        self.retry_s = retry_s


def read_key(path: Path = KEY_FILE) -> str:
    key = read_setting("GROQ_API_KEY", path)
    if not key:
        raise GroqError(f"no GROQ_API_KEY in {path}", fixed.NO_KEY)
    return key


def as_wav(samples: np.ndarray, rate: int) -> bytes:
    file = io.BytesIO()
    with wave.open(file, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.astype("<i2").tobytes())
    return file.getvalue()


def pieces(text: str) -> list[str]:
    """Whole sentences together, for few requests. The first piece is short. Only very long sentences are cut."""
    packed: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        for part in textwrap.wrap(sentence, MAX_CHARACTERS):
            limit = FIRST_CHARACTERS if len(packed) == 1 else MAX_CHARACTERS
            if packed and len(packed[-1]) + 1 + len(part) <= limit:
                packed[-1] += " " + part
            else:
                packed.append(part)
    return packed


class Groq:
    def __init__(self, key: str, transport: httpx.BaseTransport | None = None,
                 usage: Usage | None = None):
        self.usage = usage
        self._http = httpx.Client(
            base_url=URL, headers={"Authorization": f"Bearer {key}"},
            timeout=httpx.Timeout(15, connect=5), transport=transport)

    def transcribe(self, samples: np.ndarray, rate: int) -> str:
        """Returns the text, or "" if there was no speech."""
        answer = self.post(
            "/audio/transcriptions",
            files={"file": ("speech.wav", as_wav(samples, rate), "audio/wav")},
            data={"model": SPEECH_MODEL, "language": "en", "prompt": NAMES, "temperature": "0",
                  "response_format": "verbose_json"})
        if self.usage:
            self.usage.add_speech(len(samples) / rate)
        return "".join(
            s["text"] for s in answer.get("segments", []) if s.get("no_speech_prob", 0) < NO_SPEECH
        ).strip()

    def chat(self, **request) -> dict:
        answer = self.post("/chat/completions", json=request)
        if self.usage:
            tokens = answer.get("usage") or {}
            self.usage.add_tokens(tokens.get("prompt_tokens", 0), tokens.get("completion_tokens", 0), request["model"])
        return answer

    def speak(self, text: str, voice: str) -> tuple[np.ndarray, int]:
        """Returns the samples of at most MAX_CHARACTERS of text, and how many there are in a second."""
        response = self._send("/audio/speech", json={
            "model": VOICE_MODEL, "voice": voice, "input": TONE + text, "response_format": "wav"})
        if self.usage:
            self.usage.add_voice(len(TONE + text))
        try:
            return from_wav(response.content)
        except (ValueError, EOFError, wave.Error) as e:
            raise GroqError(f"the speech is not a sound: {e!r}", fixed.BROKEN) from e

    def voice(self, name: str, backup: Synthesize | None = None) -> Synthesize:
        """Like `speech.piper`, but Groq makes the sound. `backup` says the rest when that fails."""
        rest_until = float("-inf")

        def synthesize(text: str) -> Iterator[tuple[np.ndarray, int]]:
            nonlocal rest_until
            parts = pieces(text)
            while parts and time.monotonic() >= rest_until:
                try:
                    sound = self.speak(parts[0], name)
                except GroqError as e:
                    if not backup:
                        raise
                    log.warning("the backup speaks: %s", e)
                    rest_until = time.monotonic() + VOICE_REST_S
                    break
                yield sound
                del parts[0]
            if parts:
                yield from backup(" ".join(parts))

        return synthesize

    def post(self, path: str, **request) -> dict:
        try:
            return self._send(path, **request).json()
        except ValueError as e:
            raise GroqError("the answer is not JSON", fixed.BROKEN) from e

    def _send(self, path: str, **request) -> httpx.Response:
        if self.usage and self.usage.used_up():
            raise GroqError("today's limit for Groq is reached", fixed.NO_BUDGET)
        if self.usage:
            self.usage.add_request(KINDS[path])
        started = time.monotonic()
        try:
            response = self._http.post(path, **request)
        except httpx.TimeoutException as e:
            raise GroqError(f"timeout: {e!r}", fixed.SLOW) from e
        except httpx.TransportError as e:
            raise GroqError(f"no connection: {e!r}", fixed.NO_INTERNET) from e
        log.info("%s: %d after %.2f s", path, response.status_code, time.monotonic() - started)
        if response.status_code == 401:
            raise GroqError("the key was refused", fixed.BAD_KEY)
        if response.status_code == 429:
            wait = response.headers.get("retry-after", "?")
            raise LimitReached(f"limit reached, retry after {wait} s", fixed.NO_REQUESTS, _seconds(wait))
        if response.is_error and _code(response) == "blocked_api_access":
            raise GroqError("the monthly spend limit at Groq is reached", fixed.NO_MONTH)
        if response.is_error:
            raise GroqError(f"error {response.status_code} {_code(response)}", fixed.BROKEN)
        return response


def _seconds(text: str, normal: float = 60.0) -> float:
    try:
        return min(max(float(text), 0.0), 3600.0)
    except ValueError:
        return normal


def _code(response: httpx.Response) -> str:
    """Groq's name for the error. Its message is left out, because it could repeat what someone said."""
    try:
        return str(response.json()["error"]["code"])
    except (ValueError, KeyError, TypeError):
        return "without a reason"
