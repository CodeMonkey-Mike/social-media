"""chatgpt_turns.py: the order in which a batch's shorts get the ChatGPT browser (cut from batch_graph.py, order D3-1).

batch_graph.py keeps the one instance the build step uses, CHATGPT_TURNS, and passes it in: a check sets a fresh one on
that module for each of its runs (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import heapq
import itertools
import threading
from contextlib import contextmanager
from typing import List


class ChatGPTTurns:
    """In-process turn order for the ChatGPT browser among this batch's clips: a remake (fix
    round) goes before any clip's first round, then first come, first served. The cross-process
    `chatgpt` stage lock is still taken INSIDE the turn, so another process (Lane 3, a longform
    image job) is still waited for. Batch nvidia, 2026-11-24: the stage lock alone is a polling
    mutex, so clip 1's one-image remake (ready 10:25) was passed over at 11:02 for clip 3's whole
    first round (7 images, 29 min), and clip 1's build started that much later."""

    def __init__(self):
        self._cv = threading.Condition()
        self._waiting: List[tuple[int, int]] = []  # heap of (priority, seq)
        self._seq = itertools.count()
        self._busy = False

    @contextmanager
    def turn(self, remake: bool):
        with self._cv:
            ticket = (0 if remake else 1, next(self._seq))
            heapq.heappush(self._waiting, ticket)
            while self._busy or self._waiting[0] != ticket:
                self._cv.wait()
            heapq.heappop(self._waiting)
            self._busy = True
        try:
            yield
        finally:
            with self._cv:
                self._busy = False
                self._cv.notify_all()
