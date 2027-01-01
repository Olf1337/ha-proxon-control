"""Requests in the home network that had to be sent again (link_quality.py) and their sensor."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import mock_restore_cache

from custom_components.proxon_control import coordinator as co
from custom_components.proxon_control import link_quality as LQ
from custom_components.proxon_control.api import MODE_AUTO, MODE_CLOUD, HybridApi, LocalApi, ProxonError
from custom_components.proxon_control.const import DOMAIN
from custom_components.proxon_control.diagnostics import async_get_config_entry_diagnostics

from .test_demo import _setup_demo
from .test_integration import eid, make_entry, setup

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


def test_silences() -> None:
    link, drops = LQ.LinkQuality(), LQ.Drops()
    link.drops = drops
    drops.works(NOW)
    for i in range(LQ.MANY_DROPS):
        at = NOW + timedelta(minutes=i)
        drops.failed(at, "no answer")
        drops.works(at + timedelta(seconds=5))
        link.update(1000 * (i + 1), 0, at + timedelta(seconds=5))
        assert link.failed == i + 1 and link.level == ("many" if i + 1 == LQ.MANY_DROPS else "some")
    at = NOW + timedelta(hours=2)
    drops.failed(at, "a")
    drops.failed(at + timedelta(minutes=10), "b")
    assert drops.events[-1] == {"from": at.isoformat(), "to": None, "n": 2, "why": "b"}
    drops.works(at + timedelta(minutes=16))  # silent for long: switched off
    assert drops.short(at + timedelta(minutes=16)) == LQ.MANY_DROPS
    assert drops.short(NOW + timedelta(hours=25)) == 0
    again = LQ.Drops()
    again.load([*drops.dump(), "x", {"from": "x", "to": None, "n": 1, "why": ""}, {"from": "2026-12-31T10:00:00", "to": None, "n": 1, "why": ""}])
    assert again.events == drops.events
    again.load(None)
    assert again.events == drops.events
    for i in range(LQ.MAX_DROPS + 5):
        again.failed(NOW + timedelta(days=1, minutes=i), "no answer")
        again.works(NOW + timedelta(days=1, minutes=i))
    assert len(again.events) == LQ.MAX_DROPS


@pytest.mark.parametrize(("misses", "resend", "stays", "tries"), [(1, True, True, 2), (2, True, False, 2), (1, False, False, 1)])
async def test_a_failed_reading_is_tried_again(hass: HomeAssistant, local_device, misses, resend, stays, tries) -> None:
    """Silent for a moment: the values stay. Silent again: unavailable, and from then on one try per reading."""
    entry = make_entry()
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, data={**entry.data, "mode": "local", "local_host": "192.168.178.33"})
    await setup(hass, entry)
    c, sensor = entry.runtime_data, eid(hass, "sensor", "T3Frischluft")
    c.api.resend = resend
    call, seen = LocalApi._call, []

    def sometimes(self, fn):
        seen.append(1)
        if len(seen) <= misses:
            raise ProxonError("the unit at 192.168.178.33 does not answer")
        return call(self, fn)

    with patch.object(LocalApi, "_call", sometimes):
        c._schedule_read_at = co.time.monotonic()
        await c.async_refresh()
        assert (hass.states.get(sensor).state != "unavailable") is stays and len(seen) == tries
        diag = await async_get_config_entry_diagnostics(hass, entry)
        assert "192.168.178" not in str(diag)
        drop = diag["home_network"]["dropouts"][-1]
        assert drop["n"] == misses and bool(drop["to"]) is stays and "does not answer" in drop["why"]
        if not stays:
            seen[:] = []
            await c.async_refresh()
            assert len(seen) == 1 if misses == 2 else True
