import io
import json
import wave

import httpx
import numpy as np
import pytest

from rusty_voice.groq import TONE, Groq, GroqError, as_wav, pieces, read_key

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

    spoken = list(groq(answer).voice("hannah")("It is dark. Good night! " + "word " * 36))
    assert [a["input"] for a in asked] == [TONE + "It is dark. Good night!", TONE + ("word " * 36).strip()]
    assert asked[0]["voice"] == "hannah"
    samples, rate = spoken[0]
    assert (len(samples), rate, samples.dtype) == (16000, 24000, np.float32)
    assert np.allclose(samples * 32768, SOUND)


def test_a_voice_that_is_not_a_sound():
    with pytest.raises(GroqError, match="not a sound"):
        groq(lambda r: httpx.Response(200, text="oops")).speak("Hello.", "hannah")


def test_pieces_fit_in_one_request():
    long = "word " * 90
    parts = pieces(f"It is 21.5 degrees. {long}")
    assert parts[0] == "It is 21.5 degrees."
    assert all(len(TONE + p) <= 200 for p in parts) and " ".join(parts[1:]) == long.strip()
    assert pieces("One. Two! Three?") == ["One. Two! Three?"]
    a, b = "a" * 69 + ".", "b" * 69 + "."
    assert pieces(f"{a} {b} {b}") == [a, f"{b} {b}"]
    assert pieces(" ") == []


def test_backup_says_the_rest_and_groq_gets_a_rest(monkeypatch):
    now, asked, said = [100.0], [], []
    monkeypatch.setattr("rusty_voice.groq.time.monotonic", lambda: now[0])
    first, second = "word " * 36 + "one.", "word " * 36 + "two."

    def answer(request):
        asked.append(request)
        return httpx.Response(200, content=as_wav(SOUND, 24000)) if len(asked) != 2 else httpx.Response(429)

    def backup(text):
        said.append(text)
        yield np.zeros(1, np.float32), 22050

    speak = groq(answer).voice("autumn", backup)
    assert [rate for _, rate in speak(f"{first} {second}")] == [24000, 22050] and said == [second]
    list(speak("Again."))
    assert len(asked) == 2 and said[-1] == "Again."
    now[0] += 31
    list(speak("Again."))
    assert len(asked) == 3 and len(said) == 2


def fail(error):
    def answer(request):
        raise error
    return answer


@pytest.mark.parametrize("answer, spoken", [
    (lambda r: httpx.Response(401), "key"),
    (lambda r: httpx.Response(429, headers={"retry-after": "7"}), "try again later"),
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


def test_the_log_never_repeats_what_was_said():
    error = {"error": {"code": "model_terms_required", "message": "You said: my secret"}}
    with pytest.raises(GroqError) as e:
        groq(lambda r: httpx.Response(400, json=error)).speak("my secret", "autumn")
    assert str(e.value) == "error 400 model_terms_required"


def test_key(tmp_path, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    file = tmp_path / "env"
    with pytest.raises(GroqError):
        read_key(file)
    file.write_text("OTHER=1\nGROQ_API_KEY=abc\n")
    assert read_key(file) == "abc"
