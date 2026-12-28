"""Tests the driving commands on a real ESP32 with nothing connected to its pins. It needs firmware 0.4.0 or newer.

engineering/dev/esp32/.venv/bin/python engineering/qa/esp32-drive-test.py /dev/cu.usbserial-0001
"""

import json
import sys
import time

import serial

LINE = '{"type":"drive","left":%d,"right":%d}\n'
failures = 0


def check(ok, what):
    global failures
    failures += not ok
    print("pass  " if ok else "FAILED", what, flush=True)


class Board:
    def __init__(self, port):
        self.serial = serial.Serial(baudrate=115200, timeout=0.01)
        self.serial.port, self.serial.dtr, self.serial.rts = port, False, False
        self.serial.open()
        self.rest = b""
        self.sensors = set()

    def reset(self):
        self.serial.rts = True
        time.sleep(0.1)
        self.serial.reset_input_buffer()
        self.serial.rts = False

    def send(self, text):
        self.serial.write(text.encode())

    def hear(self, seconds, until=lambda message: False):
        """Returns [(time, message)], and ends early with the message that `until` wants."""
        end, heard = time.monotonic() + seconds, []
        while time.monotonic() < end:
            self.rest += self.serial.read(self.serial.in_waiting or 1)
            while b"\n" in self.rest:
                line, self.rest = self.rest.split(b"\n", 1)
                try:
                    message = json.loads(line)
                except ValueError:
                    continue  # text from the boot loader
                if message["type"] == "reading":
                    self.sensors.add(message["sensor"])
                heard.append((time.monotonic(), message))
                if until(message):
                    return heard
        return heard


def drives(heard):
    return [message for _, message in heard if message["type"] == "drive"]


def stopped(why):
    return lambda message: message.get("stopped") == why


def main():
    board = Board(sys.argv[1])
    board.reset()
    start = board.hear(12, stopped("start"))
    print("firmware", [m["firmware"] for _, m in start if m["type"] == "start"])
    check(drives(start)[-1:] == [{"type": "drive", "left": 0, "right": 0, "stopped": "start"}], "stands still after a start")

    end, wrong, board.sensors = time.monotonic() + 60, 0, set()
    speeds = [(50, 50), (-50, -50), (100, -100), (-100, 100), (1, 0), (0, 0)]
    count = 0
    while time.monotonic() < end:
        left, right = speeds[count % len(speeds)]
        count += 1
        heard = []
        for _ in range(5):  # half a second of the same command
            board.send(LINE % (left, right))
            heard += drives(board.hear(0.1))
        wrong += {"type": "drive", "left": left, "right": right} not in heard or any("stopped" in m for m in heard)
    check(not wrong, f"follows commands for a minute: {count} changes, {wrong} wrong")
    check(board.sensors == {"temperature", "humidity", "light", "tilt", "motion"}, f"all sensors report: {sorted(board.sensors)}")

    delays = []
    for _ in range(20):
        board.send(LINE % (50, 50))
        sent = time.monotonic()
        heard = board.hear(1, stopped("no command"))
        delays.append(heard[-1][0] - sent if heard and stopped("no command")(heard[-1][1]) else 9)
    check(0.18 < min(delays) and max(delays) < 0.3, f"stops without commands after {min(delays) * 1000:.0f} to {max(delays) * 1000:.0f} ms")

    for bad in ("hello\n", '{"type":"drive","left":50\n', LINE % (101, 0), LINE % (0, -101), LINE % (99999, 0), "x" * 500 + "\n"):
        board.send(LINE % (50, 50))
        board.hear(0.05)
        board.send(bad)
        heard = board.hear(0.15, stopped("broken line"))
        check(bool(heard) and stopped("broken line")(heard[-1][1]), f"stops after {bad[:30]!r}")
        board.send(bad)
        check(not drives(board.hear(0.1)), "  and doesn't turn when it is standing")

    print("There are failures" if failures else "All passed")
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
