"""Requests in the home network that had to be sent again (link_quality.py) and their sensor."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import mock_restore_cache

from custom_components.proxon_control import link_quality as LQ
from custom_components.proxon_control.api import MODE_AUTO, MODE_CLOUD, HybridApi, LocalApi
from custom_components.proxon_control.const import DOMAIN

from .test_demo import _setup_demo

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


def test_switched_off_nothing_is_counted() -> None:
    link = LQ.LinkQuality()
    link.update(500, 50, NOW)
    link.update(900, 50, NOW, count=False)
    assert (link.requests, link.resent) == (500, 50)
    link.update(1000, 51, NOW)  # on again: only what came since then
    assert (link.requests, link.resent) == (600, 51)
    link.update(1100, 51, NOW + timedelta(hours=25), count=False)
    assert link.hours == [] and link.level is None


@pytest.mark.parametrize(("before", "on"), [(None, True), ("on", True), ("off", False), ("unavailable", True)])
async def test_the_switch(hass: HomeAssistant, before: str | None, on: bool) -> None:
    """On from the start; switched off it stays so across a restart."""
    name = "switch.proxon_demo_send_lost_requests_again"
    if before:
        mock_restore_cache(hass, [State(name, before)])
    entry = await _setup_demo(hass)
    assert er.async_get(hass).async_get_entity_id("switch", DOMAIN, "demo_AnfragenWiederholen") == name
    api = entry.runtime_data.api
    assert hass.states.get(name).state == ("on" if on else "off") and api.resend is on
    for service, now in (("turn_off", False), ("turn_on", True)):
        await hass.services.async_call("switch", service, {"entity_id": name}, blocking=True)
        assert hass.states.get(name).state == ("on" if now else "off") and api.resend is now
