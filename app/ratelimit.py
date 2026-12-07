"""In-memory abuse protection (SPECIFICATION §7.3). Nothing is persisted."""
from __future__ import annotations

import hashlib
import math
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone

from .config import settings


def client_id(ip: str) -> str:
    """Salted hash of the IP; the raw address is never stored or logged."""
    return hashlib.sha256((settings.salt + ip).encode()).hexdigest()[:16]


@dataclass
class Decision:
    allowed: bool
    retry_after: int = 0
    scope: str = ""


class RateLimiter:
    def __init__(self, clock=time.monotonic, today=lambda: datetime.now(timezone.utc).date()):
        self._clock = clock
        self._today = today
        self._per_client: dict[str, deque[float]] = {}
        self._last_sweep = clock()
        self._minute: deque[float] = deque()
        self._day = today()
        self._day_count = 0

    def _sweep(self, now: float, window: int) -> None:
        """Once per window, forget clients whose last accepted request has expired."""
        if now - self._last_sweep < window:
            return
        self._last_sweep = now
        self._per_client = {c: q for c, q in self._per_client.items() if q and now - q[-1] < window}

    def check(self, client: str) -> Decision:
        now = self._clock()
        win = settings.per_client_window_s
        self._sweep(now, win)
        # per client (stored only once a request is accepted, so rejected ones use no memory)
        q = self._per_client.get(client, deque())
        while q and now - q[0] >= win:
            q.popleft()
        if len(q) >= settings.per_client_limit:
            return Decision(False, max(1, math.ceil(win - (now - q[0]))), "client")
        # global per minute
        while self._minute and now - self._minute[0] >= 60:
            self._minute.popleft()
        if len(self._minute) >= settings.global_per_minute:
            return Decision(False, max(1, math.ceil(60 - (now - self._minute[0]))), "global_minute")
        # global per day
        today = self._today()
        if today != self._day:
            self._day, self._day_count = today, 0
        if self._day_count >= settings.global_per_day:
            return Decision(False, 3600, "global_day")
        q.append(now)
        self._per_client[client] = q
        self._minute.append(now)
        self._day_count += 1
        return Decision(True)
