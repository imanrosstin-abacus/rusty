"""Hears from rusty-pi when something happens, such as being picked up, so that Rusty can speak first."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable, Iterable, Iterator

import httpx

from .senses import URL

log = logging.getLogger("rusty.news")

FRESH_S = 10  # "Whoa, I'm flying!" makes no sense later, for example after a conversation
WAIT_S = 30  # rusty-pi answers at once when something happens, and otherwise after this time
AGAIN_S = 10


class News:
    def __init__(self, url: str = URL, transport: httpx.BaseTransport | None = None,
                 clock: Callable[[], float] = time.monotonic):
        self._http = httpx.Client(base_url=url, timeout=WAIT_S + 10, transport=transport)
        self._clock = clock
        self._latest: tuple[str, float] | None = None
        threading.Thread(target=self._run, name="news", daemon=True).start()

    def waiting(self) -> bool:
        latest = self._latest
        return latest is not None and self._clock() - latest[1] < FRESH_S

    def take(self) -> str | None:
        """What happened, once. None if it is too old."""
        latest = self._latest if self.waiting() else None
        self._latest = None
        return latest and latest[0]

    def _run(self) -> None:
        reached = True
        while True:
            try:
                response = self._http.get("/event", params={"wait": WAIT_S})
                response.raise_for_status()
                if event := response.json()["event"]:
                    log.info(event)
                    self._latest = event, self._clock()
                if not reached:
                    log.info("hears again what happens")
                reached = True
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as e:
                if reached:  # not every 10 seconds the same
                    log.warning("can't hear what happens: %s", e)
                reached = False
                time.sleep(AGAIN_S)


def until(stop: Callable[[], bool], frames: Iterable) -> Iterator:
    for frame in frames:
        yield frame
        if stop():
            return
