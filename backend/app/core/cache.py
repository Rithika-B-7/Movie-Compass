"""
Minimal in-process TTL cache.

Deliberately simple — a dict with expiry timestamps, no eviction policy
beyond TTL. This is the right amount of caching for a single-process dev
deployment; a real production deployment with multiple workers would swap
this for Redis (same call sites, just a different backend) once traffic
justifies it.
"""
from __future__ import annotations

import time
from functools import wraps

_store: dict[str, tuple[float, object]] = {}


def ttl_cache(seconds: float):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__module__}.{fn.__qualname__}:{args[1:]}:{sorted(kwargs.items())}"
            now = time.monotonic()

            cached = _store.get(key)
            if cached and cached[0] > now:
                return cached[1]

            result = fn(*args, **kwargs)
            _store[key] = (now + seconds, result)
            return result

        return wrapper

    return decorator


def clear_cache() -> None:
    """Mainly for tests, or after a bulk catalog write that should bypass
    the TTL immediately."""
    _store.clear()
