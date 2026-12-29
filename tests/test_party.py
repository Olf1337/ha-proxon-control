"""Party mode: boost ventilation and every room 1 °C warmer, back by itself after three hours, a change made meanwhile kept."""
from __future__ import annotations

import asyncio
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from .test_integration import call, eid, setup


def writes(device) -> list[tuple[int, int, int]]:
    return [(w["obj"], w["address"], w["value"]) for w in device.writes]


async def test_party_on_and_back_by_itself(hass: HomeAssistant, device, freezer) -> None:
    entry = await setup(hass)
    party = eid(hass, "switch", "Partymodus")
    await call(hass, "switch", "turn_on", entity_id=party)
    # living room 20 -> 21 °C, room 1 offset 2 -> 3 (its most), room 4 offset -1 -> 0, boost ventilation on
    assert writes(device) == [(0, 150, 2100), (0, 436, 3), (0, 442, 0), (0, 380, 1)]
    state = hass.states.get(party)
    assert state.state == "on" and state.attributes["until"]
    device.writes.clear()
    # the unit ends boost ventilation after its own duration (15 minutes): started again
    freezer.tick(timedelta(minutes=15))
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "Intensivlueftung"))
    await entry.runtime_data.party.async_check()  # the check of every minute may have been quicker: started again once either way
    assert writes(device) == [(0, 380, 0), (0, 380, 1)]
    device.writes.clear()
    freezer.tick(timedelta(hours=3, minutes=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)  # the check runs as a background task of the time interval
    assert writes(device) == [(0, 150, 2000), (0, 436, 2), (0, 442, 65535), (0, 380, 0)]
    assert hass.states.get(party).state == "off"


async def test_boost_switched_off_by_hand_stays_off(hass: HomeAssistant, device, freezer) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    await c.party.async_turn_on()
    warm = c.data["NBE0MittelTemperatur"]
    freezer.tick(timedelta(minutes=5))
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "Intensivlueftung"))
    for _ in range(30):  # looked at every minute
        freezer.tick(timedelta(minutes=1))
        await c.party.async_check()
    assert not c.data["Intensivlueftung"] and c.party.active and c.data["NBE0MittelTemperatur"] == warm  # the rooms stay warmer
    await c.party.async_turn_off()
    await c.party.async_turn_on()  # the next party ventilates again
    assert c.data["Intensivlueftung"] == 1


async def test_a_change_during_the_party_stays(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    await entry.runtime_data.party.async_turn_on()
    await entry.runtime_data.async_refresh()
    await entry.runtime_data.async_write("NBE1OffsetTemperatur", 1)  # room 1 set by hand meanwhile
    device.writes.clear()
    await entry.runtime_data.party.async_turn_off()
    assert not [w for w in writes(device) if w[1] == 436] and (0, 150, 2000) in writes(device)  # room 1 keeps the 1 set meanwhile
    await entry.runtime_data.party.async_turn_off()  # already off: nothing


async def test_not_during_holiday_mode_and_survives_a_restart(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    entry.runtime_data.holiday.restore_delay = 0
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "Urlaubsmodus"))
    with pytest.raises(HomeAssistantError):
        await entry.runtime_data.party.async_turn_on()
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "Urlaubsmodus"))
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "Partymodus"))
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "switch", "Partymodus")).state == "on"
    assert entry.runtime_data.party.until > dt_util.utcnow()


async def test_party_ending_during_the_check(hass: HomeAssistant, device, freezer) -> None:
    """The check finds the boost over and waits for the lock while the party is being switched off: not started again."""
    entry = await setup(hass)
    party = entry.runtime_data.party
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "Partymodus"))
    freezer.tick(timedelta(minutes=15))
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "Intensivlueftung"))
    device.writes.clear()
    await asyncio.gather(party.async_turn_off(), party.async_check())
    assert not party.active and (0, 380, 1) not in writes(device)
