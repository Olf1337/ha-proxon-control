"""All automatic functions held for a while (pause.py): what they raised goes back, nothing new starts, then they go on."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_capture_events, async_fire_time_changed

from custom_components.proxon_control import activity as A
from custom_components.proxon_control import legionella as L
from custom_components.proxon_control.registers import MODE_COMFORT

from .test_comfort import set_raw
from .test_energy import setup_with_sensors
from .test_integration import call, eid, setup


def state(hass: HomeAssistant, platform: str, key: str):
    return hass.states.get(eid(hass, platform, key))


async def refresh(hass: HomeAssistant, entry) -> None:
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


async def pause(hass: HomeAssistant, **data) -> None:
    await call(hass, "proxon_control", "pause_automations", **data)
    await hass.async_block_till_done()


async def test_ends_by_itself_and_says_so(hass: HomeAssistant, device, freezer) -> None:
    entry = await setup(hass)
    events = async_capture_events(hass, A.EVENT_ACTIVITY)
    assert state(hass, "switch", "AutomatikPause").state == "off"
    await pause(hass, minutes=120)
    s = state(hass, "switch", "AutomatikPause")
    assert s.state == "on" and dt_util.parse_datetime(s.attributes["until"]) == dt_util.utcnow() + timedelta(hours=2)
    # kept over a restart
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert state(hass, "switch", "AutomatikPause").state == "on" and entry.runtime_data.held
    freezer.tick(timedelta(hours=2, seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert state(hass, "switch", "AutomatikPause").state == "off" and not entry.runtime_data.held
    assert [e.data["kind"] for e in events] == ["pause_on", "pause_off"]
    assert A.message(events[0].data, "de").startswith("Automatiken pausiert bis ") and A.message(events[1].data, "en") == "Automations running again"
    assert A.message({"kind": "pause_on", "until": None}, "de") == "Automatiken pausiert"


async def test_over_while_home_assistant_was_off(hass: HomeAssistant, device, freezer) -> None:
    entry = await setup(hass)
    await pause(hass, minutes=30)
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(hours=5))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert not entry.runtime_data.held and entry.runtime_data.pause.since is None


async def test_switch_until_ended_and_bad_ends(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    switch = eid(hass, "switch", "AutomatikPause")
    await call(hass, "switch", "turn_on", entity_id=switch)
    assert hass.states.get(switch).state == "on" and hass.states.get(switch).attributes["until"] is None
    with pytest.raises(ServiceValidationError):
        await pause(hass, until="2020-01-01 06:00:00")
    await pause(hass, minutes=60)  # held already: only the end changes
    since = entry.runtime_data.pause.since
    await call(hass, "switch", "turn_on", entity_id=switch)  # on already: the end stays
    assert entry.runtime_data.pause.until is not None and entry.runtime_data.pause.since == since
    await call(hass, "switch", "turn_off", entity_id=switch)
    assert hass.states.get(switch).state == "off"


async def test_until_is_local_time(hass: HomeAssistant, device, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-12-28 19:00:00+01:00")
    entry = await setup(hass)
    await pause(hass, until="2026-12-29 06:00:00")
    assert entry.runtime_data.pause.until == datetime.fromisoformat("2026-12-29T06:00:00+01:00")


async def test_night_cooling_goes_back_and_on_again(hass: HomeAssistant, device) -> None:
    set_raw(device, Betriebsart=1, T7Abluft=2500, T3Frischluft=1700)
    entry = await setup(hass)
    comfort = entry.runtime_data.comfort
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "Nachtkuehlung"))
    now = dt_util.now()
    await comfort.async_evaluate(now)
    await comfort.async_evaluate(now + timedelta(minutes=15))
    assert device.writes[-1] == {"obj": 0, "address": 54, "value": 3}
    await pause(hass)
    await comfort.async_evaluate(now + timedelta(minutes=16))
    assert device.writes[-1] == {"obj": 0, "address": 54, "value": 2}  # the level from before
    assert state(hass, "sensor", "NachtkuehlungStatus").state == "blocked" and state(hass, "switch", "Nachtkuehlung").state == "on"
    device.writes.clear()
    await comfort.async_evaluate(now + timedelta(minutes=40))
    assert device.writes == []
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "AutomatikPause"))
    await comfort.async_evaluate(now + timedelta(minutes=60))
    await comfort.async_evaluate(now + timedelta(minutes=76))
    assert device.writes[-1] == {"obj": 0, "address": 54, "value": 3}


async def test_boost_switches_the_immersion_heater_off(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "BoostGrenze"), value=42)
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "WarmwasserBoost"))
    await hass.async_block_till_done()
    assert device.writes[-1] == {"obj": 1, "address": 1, "value": 1}
    await pause(hass)
    await entry.runtime_data.comfort.async_evaluate(dt_util.now())
    assert device.writes[-1] == {"obj": 1, "address": 1, "value": 0} and {"obj": 1, "address": 0, "value": 340} in device.writes
    assert state(hass, "sensor", "BoostStatus").state == "blocked"


async def test_solar_hot_water_goes_back(hass: HomeAssistant, device) -> None:
    entry = await setup_with_sensors(hass)
    manager, now = entry.runtime_data.energy, datetime(2026, 11, 10, 12, 0, tzinfo=dt_util.get_default_time_zone())
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "SolarWarmwasser"))
    hass.states.async_set("sensor.netz", "-3800", {"unit_of_measurement": "W"})
    await manager.async_evaluate(now)
    await manager.async_evaluate(now + timedelta(minutes=10))
    assert device.writes[-1] == {"obj": 1, "address": 0, "value": 550}
    await pause(hass)
    await manager.async_evaluate(now + timedelta(minutes=11))
    assert device.writes[-1] == {"obj": 1, "address": 0, "value": 340} and state(hass, "sensor", "Energiemanager").state == "blocked"


async def test_mould_watch_in_eco_comfort(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to(datetime(2026, 1, 10, 12, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = await setup(hass)
    c = entry.runtime_data
    assert c.data["Betriebsart"] == MODE_COMFORT
    c.mold.at_risk = lambda: [0]
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "SchimmelLueften"))
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 1
    await pause(hass)
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 0
    freezer.tick(timedelta(hours=2))
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 0
    # by hand everything still works
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "Intensivlueftung"))
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 1


async def test_room_plan_catches_up(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to("2026-12-14 07:00:00+01:00")
    await hass.config.async_set_time_zone("Europe/Berlin")
    entry = await setup(hass)
    plan = entry.runtime_data.room_plan
    await call(hass, "proxon_control", "set_room_plan", room=0, on=True, comfort=22, eco=18.5, weekdays=["06:00-08:00"], weekend=[])
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "RaumWochenplan"))
    assert plan.applied == {"0": "comfort"}
    await pause(hass)
    freezer.move_to("2026-12-14 08:05:00+01:00")
    await plan.async_check()
    assert plan.applied == {"0": "comfort"}
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "AutomatikPause"))
    await hass.async_block_till_done()
    assert plan.applied == {"0": "eco"}


async def test_window_lock_and_room_limits(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c, t = entry.runtime_data, dt_util.now() + timedelta(hours=1)
    set_raw(device, NBE0PTC=1)
    await c.async_refresh()
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "FensterHeizsperre"))
    c.windows.update({"NBE0Temperatur": 21.0}, t)
    c.windows.update({"NBE0Temperatur": 19.5}, t + timedelta(minutes=3))  # open
    await c._window_heaters({"NBE0PTC": 1.0})
    assert device.writes[-1]["value"] == 0 and 0 in c._window_locked
    await pause(hass)
    await c._window_heaters({"NBE0PTC": 0.0})
    assert device.writes[-1]["value"] == 1 and not c._window_locked  # released again although the window is open
    device.writes.clear()
    await call(hass, "proxon_control", "set_room_limits", room=0, min_temp=18, max_temp=22)
    set_raw(device, NBE0MittelTemperatur=2500)
    await refresh(hass, entry)
    assert c.limits_outside(c.data) == [0] and device.writes == []
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "AutomatikPause"))
    await refresh(hass, entry)
    assert {"obj": 0, "address": 150, "value": 2200} in device.writes


async def test_savings_test_waits(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    await pause(hass)
    assert entry.runtime_data.trial.blocker("water") == "held"


async def test_planned_legionella_heating_is_made_up_for() -> None:
    from datetime import time
    sun = datetime(2026, 11, 22, 13, 0)
    st = L.State(plan_on=True, plan_day=6, plan_time=time(13, 0), plan_slot=sun - timedelta(days=7))

    def decide(now: datetime, blocked: bool = False) -> str | None:
        return L.decide(now, st, water=45.0, surplus_w=None, surplus_limit=1500, blocked=blocked)[0]

    assert decide(sun + timedelta(hours=1), blocked=True) is None
    st.held_until = sun + timedelta(days=2)  # held for two days from before the planned time on
    assert decide(sun + timedelta(days=2, minutes=1)) is not None


async def test_legionella_notice_during_a_long_pause(hass: HomeAssistant, device, freezer) -> None:
    entry = await setup(hass)
    leg, issue = entry.runtime_data.energy.legionella, f"legionella_risk_{entry.entry_id}"
    set_raw(device, **{"Legionellenfunktion": 0})
    now = dt_util.now()
    leg.state.plan_on, leg.state.watching_since, leg.state.last_done = True, now - timedelta(days=30), now - timedelta(days=9)
    await leg._notice(now)
    assert ir.async_get(hass).async_get_issue("proxon_control", issue) is None
    await pause(hass)
    await leg._notice(now + timedelta(hours=2))
    assert ir.async_get(hass).async_get_issue("proxon_control", issue) is None  # a short pause: no notice
    await leg._notice(now + timedelta(days=1, hours=1))
    assert ir.async_get(hass).async_get_issue("proxon_control", issue) is not None
