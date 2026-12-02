"""Core site-checking logic for Pulse.

Kept small and pure so it is easy to test without hitting the network.
"""
from __future__ import annotations

import time

import requests

# Some sites block requests that don't identify themselves, so send a
# polite User-Agent like a real monitoring tool would.
HEADERS = {"User-Agent": "Pulse-Monitor/0.1 (+https://github.com/pulse)"}


def is_up(status_code: int | None) -> bool:
    """Return True when an HTTP status code means the site is healthy.

    2xx (success) and 3xx (redirect) count as up; anything else, or no
    response at all (None), counts as down.
    """
    return status_code is not None and 200 <= status_code < 400


def check_site(url: str, timeout: float = 10.0) -> dict:
    """Fetch one URL and report whether it is up, its status, and response time."""
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=timeout, headers=HEADERS)
        status_code: int | None = response.status_code
    except requests.RequestException:
        # Any network error (DNS failure, timeout, refused connection) = down.
        status_code = None
    elapsed_ms = round((time.perf_counter() - start) * 1000)
    return {
        "url": url,
        "up": is_up(status_code),
        "status": status_code,
        "ms": elapsed_ms,
    }
