"""Requests in the home network that had to be sent again (link_quality.py) and their sensor."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.proxon_control import link_quality as LQ
from custom_components.proxon_control.api import MODE_AUTO, MODE_CLOUD, HybridApi, LocalApi

NOW = datetime(2026, 12, 31, 10, 20, tzinfo=UTC)


@pytest.mark.parametrize(("resent", "level"), [(0, "good"), (9, "good"), (10, "some"), (49, "some"), (50, "many"), (1500, "many")])
def test_levels(resent: int, level: str) -> None:
    link = LQ.LinkQuality()
    link.update(1000, resent, NOW)
    assert link.level == level and link.share == min(100, resent / 10)


def test_too_few_requests_say_nothing() -> None:
    link = LQ.LinkQuality()
    link.update(LQ.NEED - 1, 20, NOW)
    assert link.share is None and link.level is None


def test_counts_the_last_day_across_a_restart() -> None:
    link = LQ.LinkQuality()
    link.update(500, 100, NOW)
    link.update(700, 100, NOW + timedelta(hours=1))  # the counters run on: 200 more
    assert (link.requests, link.resent) == (700, 100)
    again = LQ.LinkQuality()
    again.load(link.dump())
    again.update(300, 3, NOW + timedelta(hours=2))  # after a restart they start at 0
    assert (again.requests, again.resent) == (1000, 103)
    again.update(40, 0, NOW + timedelta(hours=3))  # so they do with a new connection
    assert (again.requests, again.resent) == (1040, 103)
    again.update(40, 0, NOW + timedelta(hours=24))  # the first hour is over a day old
    assert (again.requests, again.resent) == (540, 3) and again.level == "good"
    again.load({"broken": 1})
    again.load([{"t": 1}, "x"])
    assert again.hours == []


def test_only_the_home_network_counts() -> None:
    local = LocalApi("id", "pw", "/nowhere")
    local.asked, local.resent = 12, 2
    assert HybridApi(MODE_AUTO, local, None).link_counts == (12, 2)
    assert HybridApi(MODE_CLOUD, local, None).link_counts is None
    assert HybridApi(MODE_CLOUD, None, None).link_counts is None
