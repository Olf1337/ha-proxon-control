"""Saving and putting back the unit's settings (settings_backup.py); quick actions (quick.py)."""
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.proxon_control import quick as Q
from custom_components.proxon_control import settings_backup as SB

from .test_comfort import set_raw
from .test_integration import call, setup
from .test_v09 import state


async def refresh(hass: HomeAssistant, entry) -> None:
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


async def test_save_and_put_back_settings(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    assert c.settings_backup.snapshots and c.settings_backup.snapshots[0]["kind"] == "auto"  # the weekly one, at once
    await hass.services.async_call("proxon_control", "save_settings", {}, blocking=True, return_response=True)
    snap = c.settings_backup.snapshots[-1]
    assert snap["kind"] == "manual" and "SollWassertemperatur" in snap["values"] and snap["schedule"]
    # somebody changes the water target, room 1 and Monday's first phase level at the unit
    water = snap["values"]["SollWassertemperatur"]
    set_raw(device, SollWassertemperatur=int((water - 5) * 10), NBE1OffsetTemperatur=0, ZP0_0_level=4)
    c._schedule_read_at = None  # the schedule is read again now (else every few minutes)
    await refresh(hass, entry)
    changes = state(hass, "sensor", "EinstellungenGesichert").attributes["snapshots"][0]["changes"]
    assert {d["item"] for d in changes} == {"SollWassertemperatur", "room1", "schedule0"}
    await call(hass, "proxon_control", "restore_settings", time=snap["t"])
    c._schedule_read_at = None
    await refresh(hass, entry)
    assert SB.diff(snap, c.data) == []


async def test_put_back_unknown_snapshot(hass: HomeAssistant, device) -> None:
    await setup(hass)
    with pytest.raises(HomeAssistantError):
        await call(hass, "proxon_control", "restore_settings", time="2000-01-01T00:00:00+00:00")


def test_quick_actions_are_checked() -> None:
    ok = Q.clean([{"name": " Sauna ", "minutes": 120, "steps": [{"item": "room2", "value": 24}, {"item": "Luefterstufe", "value": 3}]}])
    assert ok == [{"name": "Sauna", "minutes": 120, "steps": [{"item": "room2", "value": 24.0}, {"item": "Luefterstufe", "value": 3.0}]}]
    for bad in ([{"name": "", "minutes": 5, "steps": [{"item": "Luefterstufe", "value": 2}]}],
                [{"name": "x", "minutes": 5, "steps": [{"item": "Luefterstufe", "value": 7}]}],
                [{"name": "x", "minutes": 5, "steps": [{"item": "Betriebsart", "value": 1}]}],
                [{"name": "x", "minutes": 5, "steps": []}]):
        with pytest.raises(ValueError):
            Q.clean(bad)


async def test_quick_action_runs_and_puts_back(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    await call(hass, "proxon_control", "set_quick_actions",
               actions=[{"name": "Kochen", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}]},
                        {"name": "Bad warm", "minutes": 0, "steps": [{"item": "room1", "value": 23}]}])
    level0 = c.data["Luefterstufe"]
    await call(hass, "proxon_control", "run_quick_action", action=1)
    assert c.data["Luefterstufe"] == 4 and state(hass, "sensor", "Schnellaktion").state == "Kochen"
    # its minutes are over: the level goes back
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=31))
    await hass.async_block_till_done()
    assert c.data["Luefterstufe"] == level0 and c.quick.running is None
    # open-ended: stays until ended; changed meanwhile by somebody: stays as it is
    await call(hass, "proxon_control", "run_quick_action", action=2)
    assert Q.current(c.data, "room1") == 23
    set_raw(device, NBE1OffsetTemperatur=1)
    await refresh(hass, entry)
    await call(hass, "proxon_control", "stop_quick_action")
    await refresh(hass, entry)
    assert Q.current(c.data, "room1") == c.data["NBE1MittelTemperatur"] + 1 and c.quick.running is None
