"""Retry helper for flaky downstream calls (warehouse API, review service)."""
from __future__ import annotations

import functools
import random
import time
from typing import Callable, TypeVar

T = TypeVar("T")


class RetryError(RuntimeError):
    pass


def backoff_delays(attempts: int, base_s: float = 0.05, cap_s: float = 2.0, jitter: bool = True) -> list[float]:
    """Exponential backoff delays before attempt 2..attempts."""
    delays = []
    for i in range(attempts - 1):
        d = min(cap_s, base_s * (2 ** i))
        if jitter:
            d = random.uniform(0, d)
        delays.append(d)
    return delays


def retry(attempts: int = 3, exceptions: tuple[type[BaseException], ...] = (Exception,),
          sleep: Callable[[float], None] = time.sleep, jitter: bool = True):
    if attempts < 1:
        raise ValueError("attempts must be >= 1")

    def deco(fn: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs) -> T:
            delays = backoff_delays(attempts, jitter=jitter)
            last: BaseException | None = None
            for i in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except exceptions as exc:  # noqa: PERF203
                    last = exc
                    if i < attempts - 1:
                        sleep(delays[i])
            raise RetryError(f"{fn.__name__} failed after {attempts} attempts") from last
        return wrapper
    return deco
