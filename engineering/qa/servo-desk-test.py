"""Turns one servo on pin 25 of the spare ESP32. Wiring: design/wiring/servo-desk-test.md. Needs firmware 0.4.0 or newer.

engineering/dev/esp32/.venv/bin/python engineering/qa/servo-desk-test.py /dev/cu.usbserial-0001 20:2 0:2 -20:2

Each step is speed:seconds, with a speed from -100 to 100. Ctrl-C stops the servo. So does a crash of this script or a
pulled cable, because the ESP32 stops 200 ms after the last command.
"""

import json
import re
import sys
import time

import serial

COMMAND_EVERY = 0.05
MAX_SECONDS = 60


def parse_steps(texts):
    steps = []
    for text in texts:
        match = re.fullmatch(r"(-?\d{1,3}):(\d+(?:\.\d+)?)", text)
        if not match or abs(int(match[1])) > 100 or not 0 < float(match[2]) <= MAX_SECONDS:
            raise SystemExit(f"{text!r} is not speed:seconds, with -100 to 100 and at most {MAX_SECONDS} s")
        steps.append((int(match[1]), float(match[2])))
    if not steps:
        raise SystemExit(__doc__)
    return steps


class Board:
    def __init__(self, port):
        self.serial = serial.Serial(baudrate=115200, timeout=0)
        self.serial.port, self.serial.dtr, self.serial.rts = port, False, False
        self.serial.open()
        self.rest = b""

    def reset(self):
        self.serial.rts = True
        time.sleep(0.1)
        self.serial.reset_input_buffer()
        self.serial.rts = False

    def send(self, speed):
        self.serial.write(b'{"type":"drive","left":%d,"right":0}\n' % speed)

    def messages(self):
        self.rest += self.serial.read(4096)
        *lines, self.rest = self.rest.split(b"\n")
        for line in lines:
            try:
                message = json.loads(line)
            except ValueError:
                continue  # text from the boot loader
            if isinstance(message, dict):
                yield message

    def firmware(self):
        end = time.monotonic() + 5
        while time.monotonic() < end:
            for message in self.messages():
                if message.get("type") == "start":
                    return message["firmware"]
            time.sleep(0.01)
        raise SystemExit("The ESP32 doesn't answer")


def run(board, speed, seconds):
    """Returns whether the ESP32 confirmed the speed and never stopped by itself."""
    confirmed, stopped = False, None
    start = time.monotonic()
    while (now := time.monotonic()) < start + seconds:
        board.send(speed)
        for message in board.messages():
            if message.get("type") == "drive":
                stopped = message.get("stopped") or stopped
                confirmed = confirmed or message.get("left") == speed and "stopped" not in message
        time.sleep(max(0, min(COMMAND_EVERY, start + seconds - now)))
    good = confirmed and not stopped
    print(f"speed {speed:4d}, {time.monotonic() - start:.2f} s:", "ok" if good else f"PROBLEM, confirmed {confirmed}, stopped: {stopped}", flush=True)
    return good


def main():
    steps = parse_steps(sys.argv[2:])
    board = Board(sys.argv[1])
    board.reset()
    firmware = board.firmware()
    print("firmware", firmware)
    if tuple(map(int, firmware.split("."))) < (0, 4, 0):
        raise SystemExit("Too old. Is this the ESP32 from Rusty?")
    board.send(0)
    time.sleep(COMMAND_EVERY)
    list(board.messages())  # the report "stopped: start" is no problem
    try:
        return not all([run(board, speed, seconds) for speed, seconds in steps])
    finally:
        board.send(0)
        board.serial.flush()
        print("stopped")


if __name__ == "__main__":
    sys.exit(main())
