# Speed test of the voice program on the Pi

Can Rusty's Pi do what the [voice prototype](../../dev/voice) does on the Mac?

```bash
engineering/qa/pi-voice-speed/speed-test.sh prepare   # packs everything, without the Pi
engineering/qa/pi-voice-speed/speed-test.sh           # also copies it to the Pi, runs it, and removes it again
```

`speed-test.sh speaking` is the second test: does the Pi hear "Hey Rusty" and "wait wait wait" in time while it speaks with Groq's voice? It computes what a microphone would hear in a room. The first time, Groq makes the story in Rusty's voice.

Both tests need no microphone or loudspeaker. On the Pi, they have no internet. rusty-pi keeps running. The test ends early at 78 °C, or when less than 80 MB of memory is free. Iman said on 2026-12-27 that tests on the Pi need no question first.

## Results, 2026-12-27

Pi 3B, rusty-pi running, no fan. Whether the lid was on is not noted. The Mac is an Intel i9.

| Part | Pi | Mac |
| --- | --- | --- |
| Piper loads, once | 9.1 s | 1.0 s |
| **Piper, a sentence of 10 words (goal: under 1 s)** | **2.7 to 5.3 s, average 3.6 s** | 0.11 to 0.18 s |
| Wake word, of every 80 ms | 45 ms, worst 70 | 2 ms |
| Words that interrupt, of every 80 ms | 42 ms, worst 47 | 2 ms |
| Is it speech?, of every 80 ms | 7 ms, worst 21 | 0.5 ms |
| Remove Rusty's own voice, of every 80 ms | 21 ms, worst 236 | 1.4 ms |
| A story of 27 s while listening: ready after | 39 s, the first sentence after 5.8 s | 1.0 s, 0.1 s |
| The listener meanwhile | up to 14 s late | never late |
| Waiting for the wake word | 65 % of one core, never late | 8 % |

- **Power:** no low voltage and no slowdown (`0x0` before, during and after).
- **Temperature:** 73.6 °C at most, during the story of 40 s. Waiting for the wake word stays at 59 to 61 °C.
- **Memory:** the whole test used 451 MB, and 141 MB stayed free at the lowest, with about 100 MB moved to the SD card (swap). The kernel of the Pi has no memory limits for containers.

## What it means

- **Hearing "Hey Rusty" on the Pi works.**
- **Piper on this Pi is too slow**, also for long answers: speech takes longer to prepare than to say, so it would have gaps.
- Interrupting takes about 62 of every 80 ms by itself, so next to Piper it falls behind. The second test shows that it keeps up without Piper.

## Results of the second test, 2026-12-27: Rusty speaks with Groq's voice

A story of 36 s in the voice "autumn", in a computed room. Four computer voices say "Hey Rusty" and "Wait, wait, wait", as loud as Rusty.

| | Pi | Mac |
| --- | --- | --- |
| **Interruptions heard** | **8 of 8** | 8 of 8 |
| When it stops | 0.02 to 0.38 s before the end of the clip | 0.13 to 0.58 s before |
| Stopped without a reason | never, highest score 0.00 when nobody speaks | the same |
| How late it listens | usually 0.09 s, at most 0.74 s | usually 0.01 s, at most 0.04 s |
| Work | 89 % of one core | 10 % |

- Highest temperature 59.1 °C. At least 347 MB of memory stayed free. No low voltage.
- **Groq makes the voice, and the Pi listens: that works.** One core has little room left for playing the sound at the same time, which is not tested yet.
- **Repeated the same day, after [making it lighter](../../../missions/phase-2-talk/tasks/01-lighter-listening.md): 63 to 64 % of one core**, usually 0.05 s late and at most 0.26 s. Again 8 of 8 heard and none without a reason, 0.05 to 0.45 s before the end of the clip. Of every 80 ms, the word models now take 37 ms and the echo filter 11 ms.
- Real voices, a real room and the USB microphone are harder than this test.
