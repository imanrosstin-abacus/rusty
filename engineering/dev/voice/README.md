# Voice

Lets you talk to Rusty. It runs on the Mac, with the Mac's microphone and speakers, and is being moved to the Pi. See the [mission](../../../missions/voice-prototype/mission.md) and the [design](../../../design/phase-2-talk.md).

**Status:** it can speak, and turn what you say into text. You can talk with it after "Hey Rusty". It is a prototype and still being tested.

## Set up

Run this once. It needs any Python 3. Everything stays in this folder: Python 3.12, the packages, and a voice of about 60 MB. To remove it all, delete `.tools`, `.venv` and `voices`.

```bash
engineering/dev/voice/setup.sh
```

The Groq key belongs in `~/.config/rusty/env`, outside the project. See [how to add or replace it](../../deploy/deploy.md#the-groq-key).

## Use

From this folder:

| What | Command |
| --- | --- |
| **Talk with Rusty**: say "Hey Rusty", then ask | `.venv/bin/python -m rusty_voice.talk` |
| Only test the wake word, without internet | `.venv/bin/python -m rusty_voice.wake` |
| Test interrupting Rusty, 5 times, without internet | `.venv/bin/python -m rusty_voice.interrupt --times 5` |
| Say something | `.venv/bin/python -m rusty_voice.say "Hello, I am Rusty."` |
| With another voice | `.venv/bin/python -m rusty_voice.say --voice en_US-lessac-medium "Hello, I am Rusty."` |
| With a voice of Groq, such as autumn, diana or hannah. The text goes to Groq | `.venv/bin/python -m rusty_voice.say --voice autumn "Hello, I am Rusty."` |
| See what you say as text, 5 times | `.venv/bin/python -m rusty_voice.hear --times 5` |
| Ask something by typing | `.venv/bin/python -m rusty_voice.chat --speak` |
| Check the answers of the real model, after a change of the prompt | `.venv/bin/python -m tests.live_check` |
| Run the tests | `.venv/bin/python -m pytest -q tests` |

Rusty's voice is `autumn` from Groq, chosen by the user on 2026-12-27. When Groq can't make it, for example without internet, the backup on this computer speaks: `en_US-hfc_female-medium`. To try another one, download it first: `.venv/bin/python -m piper_tts.download_voices --download-dir voices en_US-lessac-medium`.

Answers use [rusty-pi](../rusti-pi/README.md#run-it), which must run on this computer with the ESP32, or with the simulated one. Without it, Rusty says that it doesn't know. Another address goes in `RUSTY_URL`.

The first time, macOS asks whether the app, such as Terminal, may use the microphone. Without permission it sends only silence, and the program says so.

The sound stays in memory. It is sent to Groq to be turned into text, and never saved.

## On the Pi

`engineering/deploy/deploy.sh voice` builds it as a container of its own and ships it to Rusty. See [how to deploy](../../deploy/deploy.md). It needs the fixed sentences first: `.venv/bin/python -m rusty_voice.fixed` makes them once with Groq's voice.

- It starts with the Pi, and waits until there is a microphone, a loudspeaker and a key. Its log says what is missing.
- A USB microphone or loudspeaker wins over what is built in.
- **It keeps the words of every conversation**, with times, in one file a day on Rusty. [Read or delete them](../../deploy/deploy.md#the-conversations) from this computer. They are never in its normal log.
- Piper is not there, because the Pi is too slow for it. Without internet, Rusty says only the fixed sentences.

## How a conversation goes

- A high tone means that Rusty listens, a low tone that it stopped. Before "Hey Rusty", nothing leaves this computer.
- After an answer you can go on without "Hey Rusty". After 8 seconds of silence it stops listening.
- Say "goodbye", "stop listening" or "that was all" to end it at once. Rusty answers "Okay, bye!". It has to be the whole sentence.
- While Rusty speaks, it hears only the wake word and "wait wait wait". Both make it stop and listen to you. It ignores everything else then, because it would hear itself.
- **Rusty moves when you ask it to:** forward, back, left or right, one short step for each request. "Hey Rusty" always stops the wheels, whoever drives. "Wait wait wait" does so during a conversation. Both work without internet. They are not heard in the second or two in which Rusty thinks.
- "Hey Rusty" is `wake-words/hey_rusty.onnx`, and `hey_rusty_high.onnx` for children, trained with `training/wake_word.ipynb`. Without it, "Hey Jarvis" is used. "Wait wait wait" needs `wake-words/wait_wait_wait.onnx`.
- Rusty itself forgets the conversation when it ends. On the Mac, the words are shown in the terminal and not kept. On the Pi, they are kept for you to read, but Rusty doesn't look at them again.
- A conversation ends after 20 turns or 5 minutes. After US$1 of use in a day, Rusty stops until the next day. You can [change the limit and see the numbers](../../deploy/deploy.md#what-groq-costs-and-its-limit) of each day. The count is in `usage.json`.

## Files

- `rusty_voice/talk.py`: the conversation, which joins all other parts
- `rusty_voice/wake.py`: waits for the wake word, on this computer
- `rusty_voice/usage.py`: counts conversations, requests and cost for each day, and stops at the limit
- `rusty_voice/settings.py`: reads the settings and secrets in `~/.config/rusty`
- `rusty_voice/echo.py`: removes Rusty's own voice from the sound of the microphone while it speaks
- `rusty_voice/speech.py`: plays the sound, and holds the backup voice, Piper
- `rusty_voice/say.py`: says one sentence
- `rusty_voice/microphone.py`: records one sentence. It decides on this computer whether someone speaks, and sends nothing when it is silent
- `rusty_voice/groq.py`: sends requests to Groq, also for Rusty's voice. Every failure has a sentence that Rusty can say
- `rusty_voice/brain.py`: asks the language model for an answer. It checks each command
- `rusty_voice/drive.py`: the list of commands, and asks rusty-pi to move Rusty. It reads the PIN from `~/.config/rusty/drive.env`
- `rusty_voice/senses.py`: asks rusty-pi what Rusty senses
- `rusty_voice/awake.py`: tells rusty-pi what Rusty does in a conversation, for its eyes
- `rusty_voice/chat.py`: answers typed questions
- `rusty_voice/hear.py`: shows what you say as text
- `rusty_voice/news.py`: hears from rusty-pi when something happens, so that Rusty speaks first
- `rusty_voice/conversation_log.py`: keeps the words of the conversations, and shows or deletes them
- `rusty_voice/fixed.py`: the sentences that never change, and makes their sound once
- `rusty_voice/service.py`: runs the conversation on the Pi, and waits for what is missing
- `rusty_voice/sound.py`: chooses the microphone and the loudspeaker on the Pi
- `Dockerfile`, `compose.yaml`, `requirements-pi.txt`: the container for the Pi
- `training/wake_word.ipynb`: trains "Hey Rusty" and "Wait wait wait" on Google Colab, in 1 to 2 hours each
- `wake-words`: the trained models
- `setup.sh`, `requirements.txt`: what it needs. This Mac has an Intel chip, so `onnxruntime` stays at 1.23.2
