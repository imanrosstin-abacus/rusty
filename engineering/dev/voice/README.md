# Voice

Lets you talk to Rusty. For now it runs on the Mac, with the Mac's microphone and speakers. See the [mission](../../../missions/voice-prototype/mission.md) and the [design](../../../design/phase-2-talk.md).

**Status:** speaking only.

## Set up

Run this once. It needs any Python 3. Everything stays in this folder: Python 3.12, the packages, and three voices of about 60 MB each. To remove it all, delete `.tools`, `.venv` and `voices`.

```bash
engineering/dev/voice/setup.sh
```

The Groq key belongs in `~/.config/rusty/env`, outside the project. See [how to create it](../../../missions/voice-prototype/tasks/01-groq-key.md).

## Use

From this folder:

| What | Command |
| --- | --- |
| Say something | `.venv/bin/python -m rusty_voice.say "Hello, I am Rusty."` |
| With another voice | `.venv/bin/python -m rusty_voice.say --voice en_GB-alan-medium "Hello, I am Rusty."` |
| Run the tests | `.venv/bin/python -m pytest -q tests` |

The voices are `en_US-lessac-medium`, `en_US-ryan-medium` and `en_GB-alan-medium`.

## Files

- `rusty_voice/speech.py`: turns text into sound with Piper, sentence by sentence
- `rusty_voice/say.py`: says one sentence
- `setup.sh`, `requirements.txt`: what it needs. This Mac has an Intel chip, so `onnxruntime` stays at 1.23.2
