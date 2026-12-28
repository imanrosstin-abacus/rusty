"""Tells rusty-pi what Rusty does in a conversation, so that its eyes can show it."""

from __future__ import annotations

import logging
import queue
import threading

import httpx

from .senses import URL

log = logging.getLogger("rusty.awake")

REPEAT_S = 3  # rusty-pi takes it as over after 10 seconds without news


class Awake:
    """`with awake:` around a conversation, and `show` in it. It never raises, and never holds up the conversation.

    The faces are the expressions in rusti-pi/eyes.
    """

    def __init__(self, url: str = URL, transport: httpx.BaseTransport | None = None):
        self._http = httpx.Client(base_url=url, timeout=2, transport=transport)
        self._news: queue.Queue[dict] = queue.Queue()
        self._face: str | None = None  # None: not in a conversation
        self._next: str | None = None
        self._reached = True
        threading.Thread(target=self._run, name="awake", daemon=True).start()

    def __enter__(self) -> Awake:
        self._face = ""
        self.show("listening")
        return self

    def __exit__(self, *_) -> None:
        self._face = self._next = None
        self._news.put({"awake": False})

    def show(self, face: str, then: str | None = None) -> None:
        """`then` follows when Rusty begins to speak."""
        self._next = then
        if self._face is not None and face != self._face:
            self._face = face
            self._news.put({"awake": True, "face": face})

    def speaks(self) -> None:
        """At the first sound of every sentence."""
        if self._next:
            self.show(self._next)

    def _run(self) -> None:
        now: dict = {"awake": False}
        while True:
            try:
                now = self._news.get(timeout=REPEAT_S if now["awake"] else None)
            except queue.Empty:
                pass  # still awake, so say it again
            self._tell(now)

    def _tell(self, now: dict) -> None:
        try:
            self._http.put("/talking", json=now).raise_for_status()
            self._reached = True
        except httpx.HTTPError as e:
            if self._reached:  # not every 3 seconds the same
                log.warning("the display can't show what Rusty does: %s", e)
            self._reached = False
