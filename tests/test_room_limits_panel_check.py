"""A heating panel that heats without effect (the room doesn't get warmer for hours), and the lowest and highest target per room."""
from __future__ import annotations

from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers import issue_registry as ir
import pytest

from custom_components.proxon_control.const import CONF_ROOM_LIMITS, DOMAIN
from custom_components.proxon_control.panel_check import PanelCheck
from custom_components.proxon_control.repairs_watch import update_issues

from .test_integration import call, eid, setup


def heating(temp: float) -> dict:
    return {"NBE2PTC": 1.0, "NBE2Heizt": 1.0, "NBE2Temperatur": temp}


def test_panel_without_effect_after_three_hours() -> None:
    c, t0 = PanelCheck(), datetime(2026, 12, 17, 6, 0)
    assert c.update(heating(19.0), t0, set())["NBE2HeiztNicht"] == 0
    assert c.update(heating(19.1), t0 + timedelta(hours=2, minutes=59), set())["NBE2HeiztNicht"] == 0
    assert c.update(heating(19.0), t0 + timedelta(hours=3), set())["NBE2HeiztNicht"] == 1
    assert c.details(2)["temperature_then"] == 19.0
    # it gets warmer: the panel works, counted again from there
    assert c.update(heating(19.3), t0 + timedelta(hours=3, minutes=10), set())["NBE2HeiztNicht"] == 0
    # a panel that warms the room slowly is fine
    c2 = PanelCheck()
    flags = [c2.update(heating(18.0 + 0.1 * i), t0 + timedelta(minutes=30 * i), set())["NBE2HeiztNicht"] for i in range(12)]
    assert not any(flags)
    # not heating (reached the target, or not released), or a window open: not counted
    c3 = PanelCheck()
    c3.update(heating(19.0), t0, set())
    assert c3.update({**heating(19.0), "NBE2Heizt": 0.0}, t0 + timedelta(hours=4), set())["NBE2HeiztNicht"] == 0
    assert 2 not in c3.rooms
    c3.update(heating(19.0), t0, {2})
    assert c3.update(heating(19.0), t0 + timedelta(hours=4), {2})["NBE2HeiztNicht"] == 0
    # a room without a heating panel value: no sensor
    assert "NBE5HeiztNicht" not in c3.update({"NBE5Temperatur": 20.0}, t0, set())


async def test_panel_sensor_and_repair_notice(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    assert hass.states.get(eid(hass, "binary_sensor", "NBE0HeiztNicht")).state == "off"
    update_issues(hass, entry, {"NBE1HeiztNicht": 1.0, "NBE1name": "Bad"})
    issue = ir.async_get(hass).async_get_issue(DOMAIN, f"panel_not_warming_{entry.entry_id}")
    assert issue is not None and issue.translation_placeholders == {"unit": "Proxon", "rooms": "Bad", "hours": "3"}
    update_issues(hass, entry, {"NBE1HeiztNicht": 0.0})
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"panel_not_warming_{entry.entry_id}") is None


async def test_room_limits(hass: HomeAssistant, device, hass_read_only_user) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    thermostat = eid(hass, "climate", "NBE0Thermostat")
    await call(hass, DOMAIN, "set_room_limits", room=0, min_temp=18, max_temp=22)
    await hass.async_block_till_done()
    a = hass.states.get(thermostat).attributes
    assert (a["min_temp"], a["max_temp"], a["limit_low"], a["limit_high"]) == (18, 22, 18, 22)
    assert entry.options[CONF_ROOM_LIMITS] == {"0": [18, 22]}
    # Home Assistant refuses a target beyond them
    with pytest.raises(ServiceValidationError):
        await call(hass, "climate", "set_temperature", entity_id=thermostat, temperature=25)
    # whole degrees for the other rooms; the order of the two doesn't matter
    coord.set_room_limits(3, 23.4, 18.6)
    assert coord.room_limits(3) == (18.6, 23.4) and coord.clamp_target(3, 25) == 23 and coord.clamp_target(3, 15) == 19
    # a target outside (set at the room panel, in the app, by the party mode) is put back - once, not at every reading
    coord.async_write = AsyncMock()
    data = {**coord.data, "NBE0MittelTemperatur": 25.0}
    assert coord.limits_outside(data) == [0]
    await coord._limits_back(data)
    coord.async_write.assert_awaited_once_with("NBE0MittelTemperatur", 22.0)
    await coord._limits_back(data)
    assert coord.async_write.await_count == 1
    # the room plan keeps to them too
    assert coord.clamp_target(0, 24) == 22
    # left out: no limits any more
    await call(hass, DOMAIN, "set_room_limits", room=0)
    coord.set_room_limits(3, None, None)
    assert CONF_ROOM_LIMITS not in entry.options and coord.room_limits(0) == (None, None)
    # admins only
    with pytest.raises(Unauthorized):
        await hass.services.async_call(DOMAIN, "set_room_limits", {"room": 0, "max_temp": 20}, blocking=True,
                                       context=Context(user_id=hass_read_only_user.id))
