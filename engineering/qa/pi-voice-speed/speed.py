"""Measures on this computer how fast the parts of the voice program are, and how warm it gets, and how much memory they take.

It needs no microphone, loudspeaker or internet. speed-test.sh runs it on Rusty.
"""

import os
import threading
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np

from rusty_voice.echo import EchoCanceller, Played
from rusty_voice.interrupt import STORY
from rusty_voice.microphone import FRAME, FRAME_S, RATE, speech_detector
from rusty_voice.speech import piper
from rusty_voice.wake import interruption, wake_word

TEN_WORDS = "It is warm and quiet here, and nobody moved today."
STOP_C = 78  # the Pi slows itself down from 80 °C
COOL_C = 60  # each heavy part starts below this
STOP_MB = 80  # less free memory than this could harm rusty-pi
HEAT = Path("/sys/class/thermal/thermal_zone0/temp")


def temperature() -> float:
    return int(HEAT.read_text()) / 1000 if HEAT.exists() else 0.0


def megabytes(file: str, name: str) -> float:
    """One value from a file of Linux, such as MemAvailable. Not a number where that file is missing, as on a Mac."""
    if not Path(file).exists():
        return float("nan")
    return next(int(line.split()[1]) / 1024 for line in Path(file).read_text().splitlines() if line.startswith(name))


def free() -> float:
    return megabytes("/proc/meminfo", "MemAvailable:")


def watch() -> None:
    """Ends the test before the Pi gets too hot or runs out of memory."""
    while not (temperature() >= STOP_C or free() < STOP_MB):
        time.sleep(0.2)
    print(f"STOPPED: {temperature():.1f} °C, {free():.0f} MB free", flush=True)
    os._exit(1)


def cool_down() -> None:
    end = time.monotonic() + 120
    while temperature() > COOL_C and time.monotonic() < end:
        time.sleep(1)


def show(name: str, value: str) -> None:
    print(f"{name:<42} {value:<38} {temperature():.1f} °C, "
          f"uses {megabytes('/proc/self/status', 'VmRSS:'):.0f} MB, {free():.0f} MB free", flush=True)


def per_frame(name: str, work: Callable[[np.ndarray], object], frames: list[np.ndarray]) -> None:
    times = []
    for frame in frames:
        started = time.perf_counter()
        work(frame)
        times.append((time.perf_counter() - started) * 1000)
    show(name, f"{np.mean(times):.1f} ms of every 80 ms, worst {max(times):.0f}")


def listen(seconds: float, work: Callable[[np.ndarray], object], frames: list[np.ndarray],
           stop: threading.Event | None = None) -> tuple[float, float]:
    """Works on frames as fast as a microphone gives them. Returns the share of time it worked, and the longest delay."""
    started, busy, late = time.perf_counter(), 0.0, 0.0
    for i in range(int(seconds / FRAME_S)):
        if stop and stop.is_set():
            break
        due = started + i * FRAME_S
        time.sleep(max(0.0, due - time.perf_counter()))
        begin = time.perf_counter()
        work(frames[i % len(frames)])
        busy += time.perf_counter() - begin
        late = max(late, time.perf_counter() - due - FRAME_S)
    return busy / (time.perf_counter() - started), late


def main() -> None:
    threading.Thread(target=watch, daemon=True).start()
    show("Start", "")
    started = time.perf_counter()
    synthesize = piper()
    list(synthesize("Hello."))
    show("Piper loads, once", f"{time.perf_counter() - started:.1f} s")
    for _ in range(5):
        time.sleep(3)
        started = time.perf_counter()
        sound = sum(len(samples) / rate for samples, rate in synthesize(TEN_WORDS))
        show("Piper, 10 words (goal: under 1 s)", f"{time.perf_counter() - started:.2f} s for {sound:.1f} s of speech")

    noise = (np.random.default_rng(0).normal(size=100 * FRAME) * 300).astype(np.int16)
    frames = list(noise.reshape(-1, FRAME))
    wake = wake_word()
    show("Wake word loaded", "")
    stop_word = interruption()(STORY)
    show("Words that interrupt loaded", "")
    is_speech = speech_detector()
    for model in (wake, stop_word):
        model.heard(frames[0])
    per_frame("Wake word", wake.heard, frames)
    per_frame("Words that interrupt", stop_word.heard, frames)
    per_frame("Is it speech?", is_speech, frames)

    played = Played()
    played.start()
    played.add(0, noise / 32768, RATE)
    echo, position = EchoCanceller(played), 0
    heard = np.roll(noise, RATE // 2)

    def clean(frame: np.ndarray) -> np.ndarray:
        nonlocal position
        cleaned = echo.clean(frame, position, played.started)
        position += FRAME
        return cleaned

    per_frame("Remove Rusty's own voice", clean, list(heard.reshape(-1, FRAME)))

    # Everything at once: prepare the sentences of a story, while listening for someone who interrupts
    cool_down()
    finished = threading.Event()
    result = []
    listener = threading.Thread(
        target=lambda: result.append(listen(120, lambda f: stop_word.heard(clean(f)), frames, finished)))
    listener.start()
    started = time.perf_counter()
    first, sound = 0.0, 0.0
    for samples, rate in synthesize(STORY):
        first = first or time.perf_counter() - started
        sound += len(samples) / rate
    took = time.perf_counter() - started
    finished.set()
    listener.join()
    show("Story while listening", f"first sentence {first:.1f} s, {took:.1f} s for {sound:.0f} s")
    show("  the listener meanwhile", f"at most {result[0][1]:.2f} s late" if result else "stopped")

    cool_down()
    for minute in range(3):
        share, late = listen(60, wake.heard, frames)
        show(f"Wait for the wake word, minute {minute + 1}", f"{share:.0%} of one core, {late:.2f} s late")


if __name__ == "__main__":
    main()
