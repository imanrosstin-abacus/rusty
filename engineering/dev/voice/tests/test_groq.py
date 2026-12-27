import io
import json
import wave

import httpx
import numpy as np
import pytest

from rusty_voice.groq import Groq, GroqError, as_wav, read_key, sentences

SOUND = np.arange(16000, dtype=np.int16)


def groq(answer):
    """A pretend Groq. answer(request) returns a response, or raises."""
    return Groq("secret-key", transport=httpx.MockTransport(answer))


def test_transcribe():
    def answer(request):
        assert request.url == "https://api.groq.com/openai/v1/audio/transcriptions"
        assert request.headers["authorization"] == "Bearer secret-key"
        assert b"whisper-large-v3-turbo" in request.read() and b"RIFF" in request.content
        return httpx.Response(200, json={"segments": [
            {"text": " Is it dark?", "no_speech_prob": 0.01},
            {"text": " Thank you.", "no_speech_prob": 0.9}]})

    assert groq(answer).transcribe(SOUND, 16000) == "Is it dark?"


def test_wav():
    with wave.open(io.BytesIO(as_wav(SOUND, 16000))) as w:
        assert (w.getframerate(), w.getnchannels(), w.getnframes()) == (16000, 1, 16000)
        assert np.array_equal(np.frombuffer(w.readframes(16000), "<i2"), SOUND)


@pytest.mark.parametrize("length", [None, b"\xff\xff\xff\xff"])  # a streamed file does not know its length
def test_voice(length):
    asked = []

    def answer(request):
        asked.append(json.loads(request.read()))
        file = as_wav(SOUND, 24000)
        return httpx.Response(200, content=file if length is None else file[:40] + length + file[44:])

    spoken = list(groq(answer).voice("hannah")("It is dark. Good night!"))
    assert [a["input"] for a in asked] == ["It is dark.", "Good night!"]
    assert asked[0]["voice"] == "hannah"
    samples, rate = spoken[0]
    assert (len(samples), rate, samples.dtype) == (16000, 24000, np.float32)
    assert np.allclose(samples * 32768, SOUND)


def test_a_voice_that_is_not_a_sound():
    with pytest.raises(GroqError, match="not a sound"):
        groq(lambda r: httpx.Response(200, text="oops")).speak("Hello.", "hannah")


def test_sentences_fit_in_one_request():
    long = "word " * 90
    pieces = sentences(f"It is 21.5 degrees. {long}")
    assert pieces[0] == "It is 21.5 degrees."
    assert all(len(p) <= 200 for p in pieces) and " ".join(pieces[1:]) == long.strip()
    assert sentences(" ") == []


def fail(error):
    def answer(request):
        raise error
    return answer


@pytest.mark.parametrize("answer, spoken", [
    (lambda r: httpx.Response(401), "key"),
    (lambda r: httpx.Response(429, headers={"retry-after": "7"}), "free questions"),
    (lambda r: httpx.Response(500, text="oops"), "went wrong"),
    (lambda r: httpx.Response(200, text="<html>"), "went wrong"),
    (fail(httpx.ConnectError("x")), "no internet"),
    (fail(httpx.ReadTimeout("x")), "slow"),
])
def test_every_failure_has_a_sentence(answer, spoken):
    with pytest.raises(GroqError) as e:
        groq(answer).transcribe(SOUND, 16000)
    assert spoken in e.value.spoken
    assert "secret-key" not in str(e.value)


def test_key(tmp_path, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    file = tmp_path / "env"
    with pytest.raises(GroqError):
        read_key(file)
    file.write_text("OTHER=1\nGROQ_API_KEY=abc\n")
    assert read_key(file) == "abc"
