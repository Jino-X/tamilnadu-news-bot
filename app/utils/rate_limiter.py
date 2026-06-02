import time
from collections import defaultdict
from typing import Dict, Tuple

from app.utils.logger import get_logger

logger = get_logger(__name__)


class RateLimiter:
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: Dict[str, list] = defaultdict(list)

    def is_allowed(self, key: str) -> Tuple[bool, int]:
        current_time = time.time()
        window_start = current_time - self.window_seconds

        self._requests[key] = [
            req_time for req_time in self._requests[key] if req_time > window_start
        ]

        if len(self._requests[key]) >= self.max_requests:
            oldest_request = min(self._requests[key])
            retry_after = int(oldest_request + self.window_seconds - current_time) + 1
            logger.warning(f"Rate limit exceeded for key: {key}")
            return False, retry_after

        self._requests[key].append(current_time)
        remaining = self.max_requests - len(self._requests[key])
        return True, remaining

    def reset(self, key: str) -> None:
        if key in self._requests:
            del self._requests[key]
            logger.debug(f"Rate limit reset for key: {key}")

    def reset_all(self) -> None:
        self._requests.clear()
        logger.debug("All rate limits reset")


rate_limiter = RateLimiter(max_requests=30, window_seconds=60)
