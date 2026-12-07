"""In-memory abuse protection (SPECIFICATION §7.3). Nothing is persisted."""
from __future__ import annotations

import hashlib
import math
import time
from collections import defaultdict, deque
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
        self._per_client: dict[str, deque[float]] = defaultdict(deque)
        self._minute: deque[float] = deque()
        self._day = today()
        self._day_count = 0

    def check(self, client: str) -> Decision:
        now = self._clock()
        # per client
        q = self._per_client[client]
        win = settings.per_client_window_s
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
        self._minute.append(now)
        self._day_count += 1
        if len(self._per_client) > 5000:           # bound memory
            for k in [k for k, v in self._per_client.items() if not v]:
                del self._per_client[k]
        return Decision(True)
