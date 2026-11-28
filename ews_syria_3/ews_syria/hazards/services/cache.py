"""Fault-tolerant, versioned cache helper.

* All visitors share one computed copy of each dashboard dataset.
* `invalidate()` bumps a version number, so every cached item refreshes at once
  when new alerts are evaluated (needs a shared cache such as Redis; with the
  local in-memory cache each worker simply refreshes after EWS_CACHE_SECONDS).
* A short lock stops hundreds of visitors from rebuilding the same item together.
* If the cache is down the site keeps working (it just reads the database).
"""
import logging
import time

from django.conf import settings
from django.core.cache import cache

log = logging.getLogger("hazards.cache")
VERSION_KEY = "ews:version"


def _version():
    try:
        v = cache.get(VERSION_KEY)
        if v is None:
            cache.add(VERSION_KEY, 1, None)
            v = cache.get(VERSION_KEY) or 1
        return v
    except Exception:
        log.warning("cache unavailable (version)", exc_info=True)
        return 0


def cached(name, builder, ttl=None):
    ttl = ttl or settings.EWS_CACHE_SECONDS
    key = f"ews:{_version()}:{name}"
    try:
        val = cache.get(key)
        if val is not None:
            return val
    except Exception:
        log.warning("cache unavailable (get)", exc_info=True)
        return builder()

    lock, have_lock = key + ":lock", True
    try:
        have_lock = cache.add(lock, 1, 15)
        if not have_lock:                      # someone else is building it: wait briefly
            for _ in range(20):
                time.sleep(0.1)
                val = cache.get(key)
                if val is not None:
                    return val
    except Exception:
        log.warning("cache unavailable (lock)", exc_info=True)
        have_lock = False

    val = builder()
    try:
        cache.set(key, val, ttl)
        if have_lock:
            cache.delete(lock)
    except Exception:
        log.warning("cache unavailable (set)", exc_info=True)
    return val


def invalidate():
    try:
        cache.incr(VERSION_KEY)
    except ValueError:
        cache.set(VERSION_KEY, 2, None)
    except Exception:
        log.warning("cache unavailable (invalidate)", exc_info=True)
