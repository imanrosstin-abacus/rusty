# Phase 2: Talk

**Goal:** Rusty answers when called, holds a conversation, obeys voice commands, and costs nothing while idle.

**Decision:** audio may go to external APIs after the wake word. We design for Groq.

## Specs

| Spec | Value |
| --- | --- |
| Distance | Understands normal speech at 1.5 m while standing still. We measure how far it really goes. |
| Awareness | Answers use the summary of the surroundings from [phase 1](phase-1-sense.md) |
| Delay | Starts to answer within 3 s |
| False wake-ups | Fewer than 1 a day |
| Cost | Under US$0.05 per conversation, and a daily limit |

## Calculations: delay

| Step | First estimate for the Pi | Measured on the Pi | Measured on the Mac, with Piper |
| --- | --- | --- | --- |
| Silence that shows you finished speaking | 0.6 s | 0.6 s | 0.6 s |
| Speech to text | 0.5 s | 0.34 s | 0.27 s |
| Language model, the whole answer | 1.0 s | 0.26 s | 0.34 s |
| Rusty's voice, until the first sound | 0.8 s with Piper | 0.57 s with Groq, 3.6 s with Piper | 0.08 s |
| **Total** | **2.9 s** | **1.8 s with Groq, at most 2.5 s** | **1.3 s, at most 1.6 s** |

The Mac: 16 questions on 2026-12-25. The Pi: the steps are from 3 questions with real sensors on 2026-12-27, and the longest of 11 answers that day. Playing the sound adds a little that is not measured.

**Piper on our Pi 3B is too slow.** Measured on 2026-12-27: a sentence of 10 words takes 2.7 to 5.3 s, and long answers would have gaps. See the [speed test](../engineering/qa/pi-voice-speed/README.md). Waiting for the wake word works there. **Decided on 2026-12-27: Groq makes the voice, and the user chose "autumn".** Piper stays as the backup. The options were:

| Option | For | Against |
| --- | --- | --- |
| Groq's voices (chosen) | No new hardware; $22 per 1 million characters, about $0.003 an answer | Another voice than the chosen one; the free plan was too small, so we pay since 2026-12-29 |
| The Mac runs Piper | The chosen voice, free, under 0.2 s | Only while the Mac is awake |
| Raspberry Pi 5 | Everything stays inside Rusty; more power for the camera | CA$156.85 for 4 GB; a stronger power supply and a new battery plan; its speed is not measured by us |

## Calculations: cost

| Case | Cost (US$) |
| --- | --- |
| One voice command, Groq | about 0.0003 |
| 10-turn conversation, Groq with GPT-OSS 20B | about 0.003 |
| **Measured:** one question and answer, Groq | 0.0003, so 0.003 for 10 turns |
| 10-turn conversation, Claude Haiku 5.5 | about 0.02, mostly speech to text |
| 10-turn conversation, Claude Sonnet 5.6 | about 0.05 |
| No wake word, 16 hours of room sound to speech to text | **7.39 a day** |

The measured cost is counted by our program. It is not compared with Groq's usage page yet. Until 2026-12-29 we used the free plan. Its 100 requests a day for each model, and above all its 3,600 tokens of speech, ran out in one evening with stories.

This confirms the rule in the [rusty-pi README](../engineering/dev/rusti-pi/README.md): the wake word must run on the Pi. The model figures leave out thinking tokens, so keep the effort setting low.

Groq bills at least 10 seconds of audio per request. Even though Groq is cheap, the wake word stays: without it, Rusty would send every sound in the house to a server.

## Voice commands

1. The wake word is detected on the Pi.
2. The Pi records until you stop speaking. Groq Whisper turns the recording into text.
3. A Groq language model gets the text plus the summary of the surroundings. It answers, or picks a command from a fixed list.
4. rusty-pi checks the command: is it on the list, within limits, and is the path clear?
5. The ESP32 carries it out, and Rusty says what it does.

| Command | Works after | Limit |
| --- | --- | --- |
| Stop | Phase 3 | None: always allowed |
| Move forward or back, turn | Phase 3 | 0.5 m until phase 4, because Rusty can't see obstacles or stairs yet. Then 2 m or 10 s |
| How warm is it? Is it dark? Was it colder last night? | Phase 1 | None |
| Come closer | Phase 5 | Stops 0.8 m from the person |
| What is around you? | Phase 5 | None |

- Until phase 3 Rusty can't move, so it answers movement commands kindly that it can't drive yet.
- **The model only suggests.** It never controls the motors, and the stop rules on the ESP32 always win.
- If the text or the command is unclear, Rusty asks. It does not guess a movement.
- Fixed replies such as "Backing up" or "I have no internet" are made once with Groq's voice and stored, so they play at once and without internet.
- We could not confirm that Groq streams speech to text. The design sends each recording when you stop speaking.

**Prototype first:** the voice part can run on the Mac with its own microphone and a simulated Rusty. We build it after phase 0, and use it to replace the delay estimates above with measurements.

## Bottleneck: noise

Speech that is 60 dB at 1 m is 50 dB at 3 m. A plain microphone hears that much less well, and it also picks up music, the servos and Rusty's own voice.

Talking now comes before driving, so Rusty stands still and the servos are silent. That is why a cheap microphone is enough to start.

## Options

| | Option | For | Against |
| --- | --- | --- | --- |
| Wake word | **openWakeWord on the Pi (chosen)** | Free; its authors report 15 to 20 models on one Pi 3 core | "Hey Rusty" must be trained |
| | Porcupine | Under 4% of one Pi 3 core | Needs a licence key |
| Microphone | **Mini USB microphone (chosen)** | $8.95 | Short range, no noise or echo removal, no voice direction |
| | ReSpeaker XVF3800, 4 microphones | Removes echo and noise, tells where the voice comes from | About $90. Buy it only if the tests below show we need it |
| Speaker | **USB speaker (chosen)** | $18.95, one cable for power and sound | Takes a second USB port |
| Speech to text | **Groq Whisper large v3 turbo (chosen)** | Fast, US$0.04 an hour | Needs internet; streaming not confirmed |
| | Whisper on the Pi 3B | Private | Far too slow for conversation |
| Speech | Piper on the Pi | Free, no internet | Too slow on the Pi 3B, so only the backup |
| | **Groq, voice "autumn" (chosen)** | First sound after 0.7 to 1.0 s, no work for the Pi | About $0.003 an answer, about $0.01 a long story |
| Language model | **Groq, GPT-OSS 20B (chosen to start)** | One provider for both steps; can pick commands from a list | A small model, so weaker conversation |
| | Claude Haiku 5.5 | Also low cost; an alternative if conversations are too weak | A second provider and key |

## Design

- Idle → wake word → listening → thinking → speaking → listening again. Back to idle after 8 seconds of silence.
- **While Rusty speaks, it listens only for "Hey Rusty" and "wait wait wait".** It removes its own voice from the microphone. This works on the Mac, and in time on the Pi, because Groq makes the voice.
- Limits: 20 turns or 5 minutes a conversation, US$10 a day (chosen by the user on 2026-12-29), and US$5 a month at Groq. Then Rusty says so.
- "Rusty, stop" is a second wake word that works without internet. **While driving, the servo noise may drown it out**, so the stop button on the control page and the servo switch remain the reliable ways to stop.
- **The Groq key** lives in a file on the Pi that only its owner can read, never in the image, the project folder or git. [One command](../engineering/deploy/deploy.md#the-groq-key) puts it there or replaces it.
- **Rusty keeps the words of every conversation**, as text with times, never the sound. Asked for by the user on 2026-12-28. Only someone who can log in to Rusty can read them, see [how](../engineering/deploy/deploy.md#the-conversations). A log for each person comes with phase 6, because Rusty can't tell people apart yet.
- The voice program is a container of its own, next to rusty-pi. If one fails, the other goes on.
- **Rusty's eyes are green during a conversation**, from the wake word until it ends, because what you say then goes to Groq. At all other times they are not. The eyes also show what else happens, see [the list](../engineering/dev/rusti-pi/README.md#the-eyes). The background stays dark.
- **Rusty's face is two eyes.** They blink, look around while Rusty thinks, and close when it is dark and nothing has moved for 5 minutes. Only movements are drawn, so the Pi has almost nothing to do for it.

## Compromises

- No internet means no conversation. Wake word, "stop" and stored sentences still work.
- Every answer that Rusty speaks goes to Groq as text. Groq wrote it, so it learns nothing new.
- The cheap microphone saves about $80, but you have to be fairly close and speak in turns.
- What people say near Rusty after the wake word leaves the house. Guests should know that.

## Tests

1. Piper on the Pi 3B: a 10-word sentence in under 1 second. **Failed on 2026-12-27: 3.6 s on average.**
2. Wake word at 1, 1.5 and 3 m, with quiet and with music: 9 out of 10 at 1.5 m. **The result at 3 m decides about the microphone array**, because "come closer" in phase 5 needs it.
3. In phase 3, repeat it while driving.
4. A day of normal household noise: fewer than 1 false wake-up, zero API calls outside conversations.

## Sources

[openWakeWord](https://github.com/dscripka/openWakeWord), [ReSpeaker XVF3800](https://wiki.seeedstudio.com/respeaker_xvf3800_introduction/), [Claude Haiku 5.5](https://platform.claude.com/docs/en/models/haiku-5-5/overview), [Claude Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview), [speech to text prices](https://dasha.ai/blog/speech-to-text-pricing) (third-party page), [Groq speech to text](https://console.groq.com/docs/speech-to-text), [GPT-OSS 20B on Groq](https://console.groq.com/docs/model/openai/gpt-oss-20b), [Groq voices](https://console.groq.com/docs/text-to-speech/orpheus), [Groq limits](https://console.groq.com/docs/rate-limits), [Raspberry Pi 5 4 GB](https://www.pishop.ca/product/raspberry-pi-5-4gb/)
