"""Switches the light of the display on and off, with a pin of the Pi.

The pin only controls the transistor on the display's board. The light gets its power from the display's VCC.
"""

from __future__ import annotations

import fcntl
import logging
import os
import struct

log = logging.getLogger("rusty.light")

PIN = 18  # GPIO 18, which is pin 12 of the header
# From linux/gpio.h, version 2 of its interface
REQUEST = struct.Struct("=64I32sQI20x240xII20xi")  # pins, name, flags, attributes, how many pins, buffer, file
VALUES = struct.Struct("=QQ")  # values, and which pins they are for
GET_LINE = 0xC0000000 | REQUEST.size << 16 | 0xB4 << 8 | 0x07
SET_VALUES = 0xC0000000 | VALUES.size << 16 | 0xB4 << 8 | 0x0F
OUTPUT = 1 << 3


class Light:
    """Without the pin, the light just stays as it is. That never raises."""

    def __init__(self, chip: str):
        self._line: int | None = None
        self._on: bool | None = None
        if not chip:
            return
        try:
            file = os.open(chip, os.O_RDWR | os.O_CLOEXEC)
            try:
                asked = bytearray(REQUEST.pack(PIN, *[0] * 63, b"rusty display", OUTPUT, 0, 1, 0, 0))
                fcntl.ioctl(file, GET_LINE, asked)
                self._line = REQUEST.unpack(asked)[-1]
            finally:
                os.close(file)
        except OSError as e:
            log.warning("can't switch the display's light: %s", e)

    def switch(self, on: bool) -> None:
        if on == self._on:
            return
        self._on = on
        if self._line is None:
            return
        try:
            fcntl.ioctl(self._line, SET_VALUES, bytearray(VALUES.pack(int(on), 1)))
            log.info("the display's light is %s", "on" if on else "off")
        except OSError as e:
            log.warning("can't switch the display's light: %s", e)

    def close(self) -> None:
        """Then the pin is free, and the light goes off."""
        if self._line is not None:
            os.close(self._line)
            self._line = None
