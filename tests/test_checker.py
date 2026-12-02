"""Tests for pulse.checker.

These run fully offline — the one network call is replaced (monkeypatched)
with a fake, so the tests are fast and never flaky.
"""
import requests

from pulse import checker
from pulse.checker import check_site, is_up


def test_is_up_accepts_success():
    assert is_up(200) is True


def test_is_up_accepts_redirect():
    assert is_up(301) is True


def test_is_up_rejects_server_error():
    assert is_up(500) is False


def test_is_up_rejects_no_response():
    assert is_up(None) is False


def test_check_site_handles_unreachable_host(monkeypatch):
    def boom(*args, **kwargs):
        raise requests.RequestException("no network")

    monkeypatch.setattr(checker.requests, "get", boom)

    result = check_site("http://example.invalid")

    assert result["up"] is False
    assert result["status"] is None
    assert result["url"] == "http://example.invalid"
