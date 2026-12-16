"""Room schedule: comfort within the periods, setback outside, set only when a period starts or ends."""
from __future__ import annotations

from datetime import datetime

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
import pytest

from custom_components.proxon_control import room_plan as RP

from .test_integration import call, eid, setup


def test_clean_and_wanted() -> None:
    p = RP.clean({"on": 1, "comfort": 22.3, "eco": 5, "wd": [["17:00", "22:00"], ["06:00", "08:00"], ["09:00", "10:00"]], "we": []})
    assert p == {"on": True, "comfort": 22.5, "eco": 10.0, "wd": [["06:00", "08:00"], ["17:00", "22:00"]], "we": []}
    with pytest.raises(ValueError):
        RP.clean({"wd": [["08:00", "06:00"]]})
    with pytest.raises(ValueError):
        RP.clean({"we": [["8:00", "9:00"]]})
    monday, saturday = datetime(2026, 12, 14, 7, 0), datetime(2026, 12, 19, 7, 0)
    assert RP.wanted(p, monday) == "comfort" and RP.wanted(p, monday.replace(hour=8)) == "eco" and RP.wanted(p, saturday) == "eco"


def target(hass: HomeAssistant) -> float:
    return float(hass.states.get(eid(hass, "climate", "NBE0Thermostat")).attributes["temperature"])


async def test_set_at_the_changes_only(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to("2026-12-14 07:00:00+01:00")  # a Monday in the morning period
    await hass.config.async_set_time_zone("Europe/Berlin")  # the plan's times are local times
    entry = await setup(hass)
    plan = entry.runtime_data.room_plan
    await call(hass, "proxon_control", "set_room_plan", room=0, on=True, comfort=22, eco=18.5, weekdays=["06:00-08:00"], weekend=[])
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "RaumWochenplan"))
    await entry.runtime_data.async_refresh()
    assert target(hass) == 22 and plan.applied == {"0": "comfort"}
    # changed by hand within the period: stays
    await call(hass, "climate", "set_temperature", entity_id=eid(hass, "climate", "NBE0Thermostat"), temperature=20.5)
    await plan.async_check(datetime.fromisoformat("2026-12-14T07:30:00+01:00"))
    await entry.runtime_data.async_refresh()
    assert target(hass) == 20.5
    # the period ends: setback
    await plan.async_check(datetime.fromisoformat("2026-12-14T08:01:00+01:00"))
    await entry.runtime_data.async_refresh()
    assert target(hass) == 18.5 and plan.applied == {"0": "eco"}
    state = hass.states.get(eid(hass, "switch", "RaumWochenplan"))
    assert state.attributes["rooms"]["0"]["wd"] == [["06:00", "08:00"]] and not state.attributes["paused"]


async def test_paused_by_party_and_bad_input(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    plan = entry.runtime_data.room_plan
    await entry.runtime_data.party.async_turn_on()
    await plan.async_set_room(0, {"on": True, "wd": [["00:00", "23:59"]], "we": [["00:00", "23:59"]]})
    await plan.async_set_on(True)
    assert plan.paused and plan.applied == {}
    with pytest.raises(HomeAssistantError):
        await plan.async_set_room(0, {"wd": [["10:00", "09:00"]]})
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.room_plan.on and entry.runtime_data.room_plan.rooms["0"]["on"]
