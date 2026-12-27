"""Measures whether this computer hears an interruption in time while Rusty speaks with a voice made elsewhere.

It needs no microphone or loudspeaker: it computes what the microphone would hear in a room. speed-test.sh speaking runs
it on Rusty. sounds/story.wav is Rusty's voice, the other files are someone who interrupts it.
"""

import queue
import threading
import time
import wave
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from rusty_voice.echo import EchoCanceller, Played
from rusty_voice.interrupt import STORY
from rusty_voice.microphone import FRAME, FRAME_S, RATE
from rusty_voice.wake import interruption
from speed import cool_down, show, watch

SOUNDS = Path(__file__).parent / "sounds"
DELAY_S = 0.15  # from playing a sound until the microphone hears it
FIRST_S, EVERY_S = 6, 5  # when someone speaks
SOON_S = 1.5  # after the words. Later than this counts as missed


def read(path: Path, rate: int | None = None) -> tuple[np.ndarray, int]:
    with wave.open(str(path)) as w:
        samples, own = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768, w.getframerate()
    if rate:
        divisor = np.gcd(rate, own)
        samples, own = resample_poly(samples, rate // divisor, own // divisor), rate
    return samples, own


def loudness(sound: np.ndarray) -> float:
    """Without the pauses."""
    return float(np.sqrt(np.mean(sound[np.abs(sound) > 0.01] ** 2)))


def microphone(story: np.ndarray, words: list[tuple[str, np.ndarray]]) -> tuple[np.ndarray, list[tuple[str, float]]]:
    """Rusty and the interruptions, equally loud. Returns the sound, and when each of them ends."""
    rng = np.random.default_rng(0)
    room = rng.normal(size=1600) * np.exp(-np.arange(1600) / 300)
    room /= np.sqrt(np.sum(room ** 2))
    echo = np.convolve(story, room)
    sound = np.concatenate([np.zeros(int(DELAY_S * RATE)), echo]) + rng.normal(size=len(echo) + int(DELAY_S * RATE)) * 1e-3
    sound *= 0.05 / loudness(sound)
    ends = []
    for i, (name, word) in enumerate(words):
        start = int((FIRST_S + i * EVERY_S) * RATE)
        if start + len(word) > len(sound):
            break
        sound[start:start + len(word)] += word * 0.05 / loudness(word)
        ends.append((name, (start + len(word)) / RATE))
    return (np.clip(sound, -1, 1) * 32767).astype(np.int16), ends


def play(name: str, story: np.ndarray, rate: int, words: list[tuple[str, np.ndarray]]) -> None:
    sound, ends = microphone(resample_poly(story, RATE // np.gcd(RATE, rate), rate // np.gcd(RATE, rate)), words)
    played, word = Played(), interruption()(STORY)
    echo = EchoCanceller(played)
    frames: queue.Queue = queue.Queue()
    count = len(sound) // FRAME
    played.start()
    started = played.started

    def loudspeaker() -> None:
        for i in range(0, len(story), 10 * rate):  # one answer of Groq is about this long
            time.sleep(max(0.0, started + i / rate - time.monotonic()))
            played.add(i, story[i:i + 10 * rate], rate)

    def give() -> None:
        for i in range(count):
            time.sleep(max(0.0, started + (i + 1) * FRAME_S - time.monotonic()))
            frames.put(i)

    for job in (loudspeaker, give):
        threading.Thread(target=job, daemon=True).start()
    busy, late, heard = 0.0, [], []
    for _ in range(count):
        i = frames.get()
        begin = time.perf_counter()
        hit = word.heard(echo.clean(sound[i * FRAME:(i + 1) * FRAME], i * FRAME, started))
        busy += time.perf_counter() - begin
        now = time.monotonic() - started
        late.append(now - (i + 1) * FRAME_S)
        if hit and (not heard or now - heard[-1] > 2):
            heard.append(now)
    show(name, f"{busy / (time.monotonic() - started):.0%} of one core, {echo.removed_db:.0f} dB quieter")
    show("  how late it listens", f"usually {np.median(late):.2f} s, at most {max(late):.2f} s")
    false = [t for t in heard if not any(end - 2 < t < end + SOON_S for _, end in ends)]
    for who, end in ends:
        times = [t - end for t in heard if end - 2 < t < end + SOON_S]
        show(f"  {who}", f"stops {times[0]:+.2f} s after the words" if times else "missed")
    show("  stopped without a reason", f"{len(false)} times, highest score at the end {word.peak:.2f}")


def main() -> None:
    threading.Thread(target=watch, daemon=True).start()
    show("Start", "")
    story, rate = read(SOUNDS / "story.wav")
    words = [(path.stem, read(path, RATE)[0]) for path in sorted(SOUNDS.glob("*.wav")) if path.stem != "story"]
    play("Nobody speaks", story, rate, [])
    for i in range(0, len(words), 4):
        cool_down()
        play("Someone interrupts", story, rate, words[i:i + 4])


if __name__ == "__main__":
    main()
