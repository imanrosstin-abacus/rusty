"""Tells rusty-pi while Rusty is awake, so that the display can show it."""

from __future__ import annotations

import logging
import queue
import threading

import httpx

from .senses import URL

log = logging.getLogger("rusty.awake")

REPEAT_S = 3  # rusty-pi takes it as over after 10 seconds without news


class Awake:
    """`with awake:` around a conversation. It never raises, and never holds up the conversation."""

    def __init__(self, url: str = URL, transport: httpx.BaseTransport | None = None):
        self._http = httpx.Client(base_url=url, timeout=2, transport=transport)
        self._news: queue.Queue[bool] = queue.Queue()
        self._reached = True
        threading.Thread(target=self._run, name="awake", daemon=True).start()

    def __enter__(self) -> Awake:
        self._news.put(True)
        return self

    def __exit__(self, *_) -> None:
        self._news.put(False)

    def _run(self) -> None:
        awake = False
        while True:
            try:
                awake = self._news.get(timeout=REPEAT_S if awake else None)
            except queue.Empty:
                pass  # still awake, so say it again
            self._tell(awake)

    def _tell(self, awake: bool) -> None:
        try:
            self._http.put("/talking", json={"awake": awake}).raise_for_status()
            self._reached = True
        except httpx.HTTPError as e:
            if self._reached:  # not every 3 seconds the same
                log.warning("the display can't show whether Rusty is awake: %s", e)
            self._reached = False
