"""Sends requests to Groq. The key comes from ~/.config/rusty/env, and is never logged."""

from __future__ import annotations

import io
import logging
import os
import re
import textwrap
import time
import wave
from collections.abc import Iterator
from pathlib import Path

import httpx
import numpy as np

from .speech import Synthesize
from .usage import Usage

log = logging.getLogger("rusty.groq")

URL = "https://api.groq.com/openai/v1"
KEY_FILE = Path.home() / ".config" / "rusty" / "env"
SPEECH_MODEL = "whisper-large-v3-turbo"
VOICE_MODEL = "canopylabs/orpheus-v1-english"
VOICES = ("autumn", "diana", "hannah", "austin", "daniel", "troy")  # the user chose autumn
MAX_CHARACTERS = 200  # of one request for speech
FIRST_CHARACTERS = 100  # a short sentence took about 0.8 s, and 190 took 2 to 2.7 s. So Rusty starts with a short piece
NAMES = "A conversation with Rusty."  # so that Whisper spells the name right
VOICE_REST_S = 30  # after a failure, the backup speaks at once instead of after another long wait
NO_SPEECH = 0.6  # Whisper invents text for noise. Above this, there was probably no speech


class GroqError(Exception):
    """`spoken` is what Rusty says about it."""

    def __init__(self, message: str, spoken: str):
        super().__init__(message)
        self.spoken = spoken


def read_key(path: Path = KEY_FILE) -> str:
    key = os.getenv("GROQ_API_KEY", "")
    if not key and path.exists():
        for line in path.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "GROQ_API_KEY":
                key = value.strip()
    if not key:
        raise GroqError(f"no GROQ_API_KEY in {path}", "I don't have a key for my ears and brain yet.")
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


def from_wav(data: bytes) -> tuple[np.ndarray, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2:
            raise ValueError(f"{w.getsampwidth() * 8} bits a sample instead of 16")
        rate, channels = w.getframerate(), w.getnchannels()
        # A streamed file does not know its length, so read what is there
        samples = np.frombuffer(w.readframes(len(data)), "<i2")
    return samples.reshape(-1, channels)[:, 0].astype(np.float32) / 32768, rate


class Groq:
    def __init__(self, key: str, transport: httpx.BaseTransport | None = None,
                 usage: Usage | None = None):
        self._usage = usage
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
        if self._usage:
            self._usage.add_speech(len(samples) / rate)
        return "".join(
            s["text"] for s in answer.get("segments", []) if s.get("no_speech_prob", 0) < NO_SPEECH
        ).strip()

    def chat(self, **request) -> dict:
        answer = self.post("/chat/completions", json=request)
        if self._usage:
            tokens = answer.get("usage") or {}
            self._usage.add_tokens(tokens.get("prompt_tokens", 0), tokens.get("completion_tokens", 0))
        return answer

    def speak(self, text: str, voice: str) -> tuple[np.ndarray, int]:
        """Returns the samples of at most MAX_CHARACTERS of text, and how many there are in a second."""
        response = self._send("/audio/speech", json={
            "model": VOICE_MODEL, "voice": voice, "input": text, "response_format": "wav"})
        if self._usage:
            self._usage.add_voice(len(text))
        try:
            return from_wav(response.content)
        except (ValueError, EOFError, wave.Error) as e:
            raise GroqError(f"the speech is not a sound: {e!r}", "Something went wrong with my voice.") from e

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
            raise GroqError("the answer is not JSON", "Something went wrong in my brain.") from e

    def _send(self, path: str, **request) -> httpx.Response:
        if self._usage and self._usage.used_up():
            raise GroqError("the daily budget is used up",
                            "I have used up my budget for today. Let's talk again tomorrow.")
        started = time.monotonic()
        try:
            response = self._http.post(path, **request)
        except httpx.TimeoutException as e:
            raise GroqError(f"timeout: {e!r}", "My brain is slow right now. Please try again.") from e
        except httpx.TransportError as e:
            raise GroqError(f"no connection: {e!r}", "I have no internet, so I can't answer.") from e
        log.info("%s: %d after %.2f s", path, response.status_code, time.monotonic() - started)
        if response.status_code == 401:
            raise GroqError("the key was refused", "My key was refused. Please check it.")
        if response.status_code == 429:
            raise GroqError(
                f"limit reached, retry after {response.headers.get('retry-after', '?')} s",
                "I have used up my free questions for now. Please try again later.")
        if response.is_error:
            raise GroqError(f"error {response.status_code}: {response.text[:300]}",
                            "Something went wrong in my brain. Please try again.")
        return response
