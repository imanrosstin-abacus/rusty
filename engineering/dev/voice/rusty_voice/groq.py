"""Sends requests to Groq. The key comes from ~/.config/rusty/env, and is never logged."""

from __future__ import annotations

import io
import logging
import os
import time
import wave
from pathlib import Path

import httpx
import numpy as np

from .usage import Usage

log = logging.getLogger("rusty.groq")

URL = "https://api.groq.com/openai/v1"
KEY_FILE = Path.home() / ".config" / "rusty" / "env"
SPEECH_MODEL = "whisper-large-v3-turbo"
NAMES = "A conversation with Rusty."  # so that Whisper spells the name right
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

    def post(self, path: str, **request) -> dict:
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
        try:
            return response.json()
        except ValueError as e:
            raise GroqError("the answer is not JSON", "Something went wrong in my brain.") from e
