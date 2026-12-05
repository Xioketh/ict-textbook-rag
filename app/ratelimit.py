import threading
import time
from collections import deque


class RateLimiter:
    """Overall limit for this instance (all users together), kept in memory."""

    def __init__(self, per_minute: int, per_day: int, clock=time.monotonic):
        self.rules = [(60, per_minute), (86_400, per_day)]
        self.clock = clock
        self.hits: deque[float] = deque()
        self.lock = threading.Lock()

    def allow(self) -> bool:
        with self.lock:
            now = self.clock()
            while self.hits and now - self.hits[0] >= 86_400:
                self.hits.popleft()
            for window, limit in self.rules:
                if sum(now - t < window for t in self.hits) >= limit:
                    return False
            self.hits.append(now)
            return True