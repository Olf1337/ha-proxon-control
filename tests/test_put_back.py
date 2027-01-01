"""What an automatic function has changed goes back to the old value, also when the unit doesn't answer for a while in between."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
import pytest

from custom_components.proxon_control import comfort as C
from custom_components.proxon_control.api import ProxonError

from .test_comfort import set_raw
from .test_energy import setup_with_sensors
from .test_integration import call, eid, setup

W = {"unit_of_measurement": "W"}


class Outage:
    """The unit doesn't answer, neither to a reading nor to a write."""

    def __init__(self, device) -> None:
        self.device = device

    def __enter__(self) -> None:
        def nothing(*_):
            raise ProxonError("no answer (test)")
        self.device.invoke = nothing

    def __exit__(self, *_) -> None:
        del self.device.invoke


async def read(hass: HomeAssistant, c) -> None:
    await c.async_refresh()
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_hot_water_target_after_an_outage(hass: HomeAssistant, device) -> None:
    c = (await setup_with_sensors(hass)).runtime_data
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "SolarWarmwasser"))
    hass.states.async_set("sensor.netz", "-3000", W)
    now = datetime(2026, 11, 10, 12, 0, tzinfo=dt_util.get_default_time_zone())
    await c.energy.async_evaluate(now)
    await c.energy.async_evaluate(now + timedelta(minutes=10))
    assert c.data["SollWassertemperatur"] == 55
    with Outage(device):
        await read(hass, c)
        await c.energy.async_evaluate(now + timedelta(minutes=15))
    await read(hass, c)
    hass.states.async_set("sensor.netz", "400", W)  # the sun is gone
    with Outage(device):  # the unit is gone just when the old target goes back
        for minutes in (45, 56):
            await c.energy.async_evaluate(now + timedelta(minutes=minutes))
    assert c.data["SollWassertemperatur"] == 55
    await c.energy.async_evaluate(now + timedelta(minutes=57))
    assert c.data["SollWassertemperatur"] == 34 and c.energy.state.active is None


async def test_legionella_heater_after_an_outage(hass: HomeAssistant, device) -> None:
    c = (await setup_with_sensors(hass)).runtime_data
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "LegionellenGeplant"))
    planned = dt_util.parse_datetime(hass.states.get(eid(hass, "sensor", "LegionellenStatus")).attributes["planned_next"])
    await c.energy.async_evaluate(planned + timedelta(minutes=1))
    assert c.data["E-Heizstab"] == 1 and c.data["Soll-E-Heizstab-Temperatur"] == 60
    with Outage(device):
        await read(hass, c)
        await c.energy.async_evaluate(planned + timedelta(minutes=5))
    set_raw(device, WarmwasserIstTemperatur=1610)  # 61 °C: done
    with Outage(device):
        await c.energy.async_evaluate(planned + timedelta(hours=1))
    await read(hass, c)
    await c.energy.async_evaluate(planned + timedelta(hours=1, minutes=1))
    assert c.data["E-Heizstab"] == 0 and c.data["Soll-E-Heizstab-Temperatur"] == 56 and c.energy.legionella.state.active is None


async def test_night_cooling_level_after_an_outage(hass: HomeAssistant, device) -> None:
    set_raw(device, Betriebsart=1, T7Abluft=2500, T3Frischluft=1700)
    c = (await setup(hass)).runtime_data
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "Nachtkuehlung"))
    now = dt_util.now()
    await c.comfort.async_evaluate(now)
    await c.comfort.async_evaluate(now + timedelta(minutes=15))
    assert c.data["Luefterstufe"] == 3
    with Outage(device):
        await read(hass, c)
        await c.comfort.async_evaluate(now + timedelta(minutes=16))
    await read(hass, c)
    device.ignore_writes = True  # the unit doesn't take the value the first time
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "Nachtkuehlung"))
    assert c.data["Luefterstufe"] == 3
    device.ignore_writes = False
    await c.comfort.async_evaluate(now + timedelta(minutes=18))
    assert c.data["Luefterstufe"] == 2 and c.comfort.cooling.state.mode is None


async def test_solar_cooling_after_an_outage(hass: HomeAssistant, device) -> None:
    set_raw(device, T7Abluft=2600)
    c = (await setup_with_sensors(hass)).runtime_data
    hass.states.async_set("sensor.netz", "-3000", W)
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "PVKuehlung"))
    await c.comfort.async_evaluate()
    assert c.data["GlobalKuehlungFreigabe"] == 1
    with Outage(device):
        await read(hass, c)
        await c.comfort.async_evaluate()
    await read(hass, c)
    device.ignore_writes = True
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "PVKuehlung"))
    device.ignore_writes = False
    await c.comfort.async_evaluate()
    assert c.data["GlobalKuehlungFreigabe"] == 0


async def test_boost_heater_goes_off_when_the_write_fails_first(hass: HomeAssistant, device) -> None:
    c = (await setup(hass)).runtime_data
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "BoostGrenze"), value=42)
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "WarmwasserBoost"))
    assert c.data["E-Heizstab"] == 1 and c.data["SollWassertemperatur"] == 55
    device.ignore_writes = True
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "WarmwasserBoost"))
    device.ignore_writes = False
    await c.comfort.async_evaluate()
    assert c.data["E-Heizstab"] == 0 and c.data["SollWassertemperatur"] == 34 and c.data["Soll-E-Heizstab-Temperatur"] == 56
    assert not c.comfort.boost.state.active and not c.comfort.boost.state.saved


async def test_room_releases_come_back_when_the_write_fails_first(hass: HomeAssistant, device) -> None:
    c = (await setup(hass)).runtime_data
    lock = eid(hass, "switch", "HeizenSperren")
    await call(hass, "switch", "turn_on", entity_id=lock)
    assert c.data["NBE1PTC"] == 0 and c.data["NBE4PTC"] == 0
    device.ignore_writes = True
    await call(hass, "switch", "turn_off", entity_id=lock)
    device.ignore_writes = False
    await c.comfort.async_evaluate()
    assert c.data["NBE1PTC"] == 1 and c.data["NBE4PTC"] == 1 and c.comfort.heatlock.state.saved == []
    assert c.comfort.heatlock.status == C.H_OFF


async def test_quick_action_ending_during_an_outage(hass: HomeAssistant, device) -> None:
    c = (await setup(hass)).runtime_data
    await call(hass, "proxon_control", "set_quick_actions",
               actions=[{"name": "Warm", "minutes": 30, "steps": [{"item": "room0", "value": 23}, {"item": "SollWassertemperatur", "value": 50}]}])
    await call(hass, "proxon_control", "run_quick_action", action=1)
    assert c.data["NBE0MittelTemperatur"] == 23
    with Outage(device):
        await read(hass, c)
        await c.quick.async_stop()
    assert c.quick.running is None
    await read(hass, c)
    assert c.data["NBE0MittelTemperatur"] == 20 and c.data["SollWassertemperatur"] == 34


async def test_mould_watch_level_when_the_write_fails_first(hass: HomeAssistant, device) -> None:
    set_raw(device, Betriebsart=2)
    c = (await setup(hass)).runtime_data
    await c._mold_fans(dict(c.data), True)
    assert c.data["Luefterstufe"] == 3 and c.mold_raised == (2, 3)
    device.ignore_writes = True
    await c._mold_fans(dict(c.data), False)
    device.ignore_writes = False
    c._retry_at = None  # five minutes later
    await read(hass, c)  # no room at risk: back now
    assert c.data["Luefterstufe"] == 2 and c.mold_raised is None


async def test_window_lock_when_the_write_fails_first(hass: HomeAssistant, device) -> None:
    c = (await setup(hass)).runtime_data
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "FensterHeizsperre"))
    set_raw(device, NBE1Temperatur=170)  # falls by 4 K
    await read(hass, c)
    assert c.data["NBE1PTC"] == 0 and c._window_locked == {1}
    set_raw(device, NBE1Temperatur=180)  # closed
    device.ignore_writes = True
    await read(hass, c)
    assert c.data["NBE1PTC"] == 0
    device.ignore_writes = False
    c._retry_at = None  # five minutes later
    await read(hass, c)
    assert c.data["NBE1PTC"] == 1 and c._window_locked == set()


async def test_raised_level_and_locked_panels_survive_a_restart(hass: HomeAssistant, device) -> None:
    set_raw(device, Betriebsart=2)
    entry = await setup(hass)
    c = entry.runtime_data
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "FensterHeizsperre"))
    await c._mold_fans(dict(c.data), True)
    set_raw(device, NBE1Temperatur=170)
    await read(hass, c)
    c.mold_raised = (2, 3)
    set_raw(device, Luefterstufe=3)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    c = entry.runtime_data
    await read(hass, c)
    assert c.data["NBE1PTC"] == 1 and c.data["Luefterstufe"] == 2  # the room's window isn't seen as open any more, no room at risk


async def test_party_goes_on_trying(hass: HomeAssistant, device, caplog) -> None:
    c = (await setup(hass)).runtime_data
    await c.party.async_turn_on()
    with Outage(device):
        await c.party.async_check(dt_util.utcnow() + timedelta(hours=4))  # over, but the unit doesn't answer: no exception
    assert c.party.active
    await c.party.async_check(dt_util.utcnow() + timedelta(hours=4))
    assert not c.party.active and c.data["NBE0MittelTemperatur"] == 20 and c.data["Intensivlueftung"] == 0


async def test_holiday_keeps_the_usual_values(hass: HomeAssistant, device) -> None:
    """Holiday mode during a boost, a quick action and a party: afterwards it is as before them, not as during them."""
    c = (await setup(hass)).runtime_data
    c.holiday.restore_delay = 0
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "BoostGrenze"), value=42)
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "WarmwasserBoost"))
    await c.party.async_turn_on()
    await call(hass, "proxon_control", "set_quick_actions",
               actions=[{"name": "Leise", "minutes": 30, "steps": [{"item": "room0", "value": 24}]}])
    await call(hass, "proxon_control", "run_quick_action", action=1)
    assert c.data["E-Heizstab"] == 1 and c.data["NBE0MittelTemperatur"] == 24 and c.data["NBE4OffsetTemperatur"] == 0
    await c.holiday.async_turn_on()
    assert not c.party.active and c.quick.running is None and c.data["NBE0MittelTemperatur"] == 18
    await c.comfort.async_evaluate()
    assert c.data["E-Heizstab"] == 0
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "WarmwasserBoost"))
    await c.holiday.async_turn_off()
    assert c.data["E-Heizstab"] == 0 and c.data["NBE0MittelTemperatur"] == 20 and c.data["NBE4OffsetTemperatur"] == -1


async def test_unit_legionella_function_is_not_left_off(hass: HomeAssistant, device) -> None:
    set_raw(device, Legionellenfunktion=1)
    c = (await setup(hass)).runtime_data
    planned = eid(hass, "switch", "LegionellenGeplant")
    await call(hass, "switch", "turn_on", entity_id=planned)
    assert c.data["Legionellenfunktion"] == 0
    device.ignore_writes = True
    with pytest.raises(HomeAssistantError):
        await call(hass, "switch", "turn_off", entity_id=planned)
    assert hass.states.get(planned).state == "on"  # still protected
    device.ignore_writes = False
    await call(hass, "switch", "turn_off", entity_id=planned)
    assert c.data["Legionellenfunktion"] == 1 and hass.states.get(planned).state == "off"
