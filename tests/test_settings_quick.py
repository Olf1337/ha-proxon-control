"""Saving and putting back the unit's settings (settings_backup.py); quick actions (quick.py)."""
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed, async_mock_service

from custom_components.proxon_control import quick as Q
from custom_components.proxon_control import settings_backup as SB
from custom_components.proxon_control.registers import MODE_COMFORT, MODE_WINTER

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
    assert ok == [{"id": ok[0]["id"], "name": "Sauna", "minutes": 120, "steps": [{"item": "room2", "value": 24.0}, {"item": "Luefterstufe", "value": 3.0}]}]
    for bad in ([{"name": "", "minutes": 5, "steps": [{"item": "Luefterstufe", "value": 2}]}],
                [{"name": "x", "minutes": 5, "steps": [{"item": "Luefterstufe", "value": 7}]}],
                [{"name": "x", "minutes": 5, "steps": [{"item": "Betriebsart", "value": 1}]}],
                [{"name": "x", "minutes": 5, "steps": []}]):
        with pytest.raises(ValueError):
            Q.clean(bad)


async def test_quick_action_runs_and_puts_back(hass: HomeAssistant, device) -> None:
    set_raw(device, Betriebsart=MODE_WINTER)  # in ECO Comfort the unit sets the level itself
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


async def test_quick_action_where_the_unit_sets_the_level(hass: HomeAssistant, device) -> None:
    """In ECO Comfort and during boost the unit chooses the level itself: the action says so instead of "running" without effect."""
    entry = await setup(hass)
    c = entry.runtime_data
    await call(hass, "proxon_control", "set_quick_actions",
               actions=[{"name": "Kochen", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}]},
                        {"name": "Boost", "minutes": 30, "steps": [{"item": "Intensivlueftung", "value": 1}]},
                        {"name": "Leise", "minutes": 30, "steps": [{"item": "Intensivlueftung", "value": 0}, {"item": "Luefterstufe", "value": 1}]},
                        {"name": "Drei", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 3}]}])
    level0 = c.data["Luefterstufe"]
    set_raw(device, Betriebsart=MODE_COMFORT)
    await refresh(hass, entry)
    with pytest.raises(HomeAssistantError) as err:
        await call(hass, "proxon_control", "run_quick_action", action=4)
    assert err.value.translation_key == "level_locked"
    assert c.quick.running is None and c.data["Luefterstufe"] == level0
    # level 4 is what the boost runs at: it is used instead, the set level stays; ending it switches the boost off again
    await call(hass, "proxon_control", "run_quick_action", action=1)
    assert c.quick.running["name"] == "Kochen" and c.data["Intensivlueftung"] == 1 and c.data["Luefterstufe"] == level0
    await call(hass, "proxon_control", "stop_quick_action")
    assert c.quick.running is None and c.data["Intensivlueftung"] == 0
    # the boost works in that mode; another action that can't start leaves the running one alone
    await call(hass, "proxon_control", "run_quick_action", action=2)
    with pytest.raises(HomeAssistantError):
        await call(hass, "proxon_control", "run_quick_action", action=4)
    assert c.quick.running["name"] == "Boost" and c.data["Intensivlueftung"] == 1
    # another mode: the running boost ends first, so the level can be set; also when the action itself ends a boost
    set_raw(device, Betriebsart=MODE_WINTER)
    await refresh(hass, entry)
    await call(hass, "proxon_control", "run_quick_action", action=1)
    assert c.quick.running["name"] == "Kochen" and c.data["Luefterstufe"] == 4 and c.data["Intensivlueftung"] == 0
    await call(hass, "proxon_control", "stop_quick_action")
    set_raw(device, Intensivlueftung=1)
    await refresh(hass, entry)
    await call(hass, "proxon_control", "run_quick_action", action=3)
    assert c.quick.running["name"] == "Leise" and c.data["Luefterstufe"] == 1


async def test_quick_action_that_fails_does_not_stay_running(hass: HomeAssistant, device) -> None:
    set_raw(device, Betriebsart=MODE_WINTER)
    entry = await setup(hass)
    c = entry.runtime_data
    await call(hass, "proxon_control", "set_quick_actions",
               actions=[{"name": "Zwei", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}, {"item": "SollWassertemperatur", "value": 50}]}])
    level0, write = c.data["Luefterstufe"], c.async_write

    async def fails(key: str, value: float) -> None:
        if key == "SollWassertemperatur":
            raise HomeAssistantError("no connection")
        await write(key, value)

    c.async_write = fails
    with pytest.raises(HomeAssistantError):
        await call(hass, "proxon_control", "run_quick_action", action=1)
    # what was already set is put back, nothing is shown as running
    assert c.quick.running is None and c.data["Luefterstufe"] == level0
    assert state(hass, "sensor", "Schnellaktion").state == "unknown"


async def test_quick_action_keeps_the_boost_going(hass: HomeAssistant, device, freezer) -> None:
    """The unit ends the boost after its own 15 minutes: started again while the action runs, unless somebody switched it off."""
    entry = await setup(hass)
    c = entry.runtime_data
    await call(hass, "proxon_control", "set_quick_actions", actions=[{"name": "Kochen", "minutes": 40, "steps": [{"item": "Luefterstufe", "value": 4}]}])
    assert c.data["Betriebsart"] == MODE_COMFORT

    async def later(minutes: float, **values) -> None:
        freezer.tick(timedelta(minutes=minutes))
        set_raw(device, **values)
        await refresh(hass, entry)

    await call(hass, "proxon_control", "run_quick_action", action=1)
    await later(0.5, IntensivlueftungsRestDauer=15)
    await later(15, Intensivlueftung=0, IntensivlueftungsRestDauer=0)  # its time is over
    assert c.data["Intensivlueftung"] == 1 and c.quick.running
    await later(0.5, IntensivlueftungsRestDauer=15)
    await later(5, Intensivlueftung=0, IntensivlueftungsRestDauer=0)  # switched off by hand
    assert c.data["Intensivlueftung"] == 0
    await later(1)
    assert c.data["Intensivlueftung"] == 0


def test_quick_action_ids() -> None:
    step = [{"item": "Luefterstufe", "value": 4}]
    old = Q.with_ids([{"name": "Kochen", "minutes": 30, "steps": step}, {"name": "Sauna", "minutes": 0, "steps": step}])
    assert [a["id"] for a in old] == ["a1", "a2"]  # saved before there were ids: the same at every start
    # moved and renamed with their ids, a new one between them, one sent without its id is found by its name
    new = Q.clean([{**old[1], "name": "Dampfbad"}, {"name": "Neu", "steps": step}, {"name": "Kochen", "steps": step}], old)
    assert [a["id"] for a in new][::2] == ["a2", "a1"] and new[1]["id"] not in ("a1", "a2", None)
    twice = Q.clean([{"id": "a1", "name": "A", "steps": step}, {"id": "a1", "name": "B", "steps": step}, {"id": "Ä <x>", "name": "C", "steps": step}], [])
    assert twice[0]["id"] == "a1" and len({a["id"] for a in twice}) == 3 and all(Q.ACTION_ID.match(a["id"]) for a in twice)


async def test_quick_action_switches(hass: HomeAssistant, device) -> None:
    """A switch for each action: on starts it, off ends it; it stays when the action is renamed or moved and goes with it."""
    entry = await setup(hass)
    c, reg = entry.runtime_data, er.async_get(hass)

    def switches() -> dict[str, str]:
        return {e.unique_id.rsplit("_", 1)[1]: e.entity_id for e in er.async_entries_for_config_entry(reg, entry.entry_id)
                if e.domain == "switch" and "_Schnellaktion_" in e.unique_id}

    assert switches() == {"a1": "switch.proxon_kochen"}
    kochen = {"name": "Kochen", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}]}
    bad = {"name": "Bad warm", "minutes": 0, "steps": [{"item": "room1", "value": 24}]}
    await call(hass, "proxon_control", "set_quick_actions", actions=[kochen, bad])
    await hass.async_block_till_done()
    ids = switches()
    other = next(i for i in ids if i != "a1")
    assert ids == {"a1": "switch.proxon_kochen", other: "switch.proxon_bad_warm"}

    await call(hass, "switch", "turn_on", entity_id="switch.proxon_kochen")
    assert hass.states.get("switch.proxon_kochen").state == "on" and c.data["Intensivlueftung"] == 1  # ECO Comfort: the boost
    until = c.quick.running["until"]
    await call(hass, "switch", "turn_on", entity_id="switch.proxon_kochen")
    assert c.quick.running["until"] == until  # runs already: goes on
    await call(hass, "switch", "turn_off", entity_id="switch.proxon_bad_warm")
    assert c.quick.running  # another one's switch doesn't end it
    # renamed and moved while it runs: the same entity, still on, shown at its new place
    await call(hass, "proxon_control", "set_quick_actions", actions=[{**bad, "id": other}, {**kochen, "id": "a1", "name": "Herd"}])
    await hass.async_block_till_done()
    st = hass.states.get("switch.proxon_kochen")
    assert st.state == "on" and st.attributes["friendly_name"] == "Proxon Herd" and st.attributes["until"] == until
    assert state(hass, "sensor", "Schnellaktion").attributes["index"] == 1
    await call(hass, "switch", "turn_on", entity_id="switch.proxon_bad_warm")  # another one: the running one ends first
    assert hass.states.get("switch.proxon_kochen").state == "off" and c.data["Intensivlueftung"] == 0
    assert hass.states.get("switch.proxon_bad_warm").attributes["until"] is None
    with pytest.raises(ServiceValidationError):  # it has no end to move
        await call(hass, "proxon_control", "extend_quick_action")
    # deleted while it runs: ended, its switch gone
    await call(hass, "proxon_control", "set_quick_actions", actions=[{**kochen, "id": "a1"}])
    await hass.async_block_till_done()
    assert c.quick.running is None and switches() == {"a1": "switch.proxon_kochen"} and hass.states.get("switch.proxon_bad_warm") is None
    with pytest.raises(HomeAssistantError):
        await c.quick.async_run_id(other)


async def test_quick_action_extended(hass: HomeAssistant, device, freezer) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    with pytest.raises(ServiceValidationError):
        await call(hass, "proxon_control", "extend_quick_action")
    await call(hass, "proxon_control", "run_quick_action", action=1)  # 30 minutes
    await call(hass, "proxon_control", "extend_quick_action")
    await call(hass, "proxon_control", "extend_quick_action", minutes=5)
    for minutes, runs in ((31, True), (18, True), (2, False)):  # ends after 50
        freezer.tick(timedelta(minutes=minutes))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
        assert bool(c.quick.running) is runs, minutes
    assert c.data["Intensivlueftung"] == 0
    await call(hass, "proxon_control", "run_quick_action", action=1)
    for _ in range(10):
        await call(hass, "proxon_control", "extend_quick_action", minutes=240)
    assert dt_util.parse_datetime(c.quick.running["until"]) == dt_util.utcnow() + timedelta(minutes=Q.MAX_MINUTES)


async def test_quick_action_started_before_there_were_ids(hass: HomeAssistant, device) -> None:
    c = (await setup(hass)).runtime_data
    c.quick.running = {"name": "Kochen", "index": 0, "until": None, "before": {}, "set": {}}
    assert c.quick.running_id == "a1"
    c.quick.running["index"] = 7
    assert c.quick.running_id is None


def test_quick_action_message_target() -> None:
    step = [{"item": "Luefterstufe", "value": 4}]
    out = Q.clean([{"name": "A", "steps": step, "notify": "notify.mobile_app_flo"}, {"name": "B", "steps": step, "notify": ""}, {"name": "C", "steps": step, "notify": None}])
    assert out[0]["notify"] == "mobile_app_flo" and "notify" not in out[1] and "notify" not in out[2]
    with pytest.raises(ValueError):
        Q.clean([{"name": "A", "steps": step, "notify": "Mein Handy"}])


async def test_quick_action_message_before_the_end(hass: HomeAssistant, device, freezer) -> None:
    """3 minutes before the end the phone gets a message; its buttons extend or end this run, an old message's do nothing."""
    entry = await setup(hass)
    c, sent = entry.runtime_data, async_mock_service(hass, "notify", "mobile_app_flo")
    action = {"id": "a1", "name": "Kochen", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}]}

    async def later(minutes: float) -> None:
        freezer.tick(timedelta(minutes=minutes))
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)

    async def tap(button: str) -> None:
        hass.bus.async_fire("mobile_app_notification_action", {"action": button})
        await hass.async_block_till_done(wait_background_tasks=True)

    await call(hass, "proxon_control", "run_quick_action", action=1)
    await later(28)
    assert sent == []  # not asked for
    await call(hass, "proxon_control", "stop_quick_action")

    await call(hass, "proxon_control", "set_quick_actions", actions=[{**action, "notify": "mobile_app_flo"}])
    await call(hass, "proxon_control", "run_quick_action", action=1)
    await later(26)
    assert sent == []
    await later(1.1)
    data = sent[0].data
    assert "Kochen" in data["title"] and [b["title"] for b in data["data"]["actions"]][0] == "+15 min"
    more, end = (b["action"] for b in data["data"]["actions"])
    await tap("SOMETHING_ELSE")
    assert len(sent) == 1
    until = dt_util.parse_datetime(c.quick.running["until"])
    await tap(more)  # longer: the message goes, another one comes before the new end
    assert dt_util.parse_datetime(c.quick.running["until"]) == until + timedelta(minutes=15)
    assert sent[1].data["message"] == "clear_notification" and sent[1].data["data"]["tag"] == data["data"]["tag"]
    await later(15.1)
    assert len(sent) == 3 and c.quick.running
    await tap(end)
    assert c.quick.running is None and c.data["Intensivlueftung"] == 0 and sent[3].data["message"] == "clear_notification"

    await call(hass, "proxon_control", "run_quick_action", action=1)  # a new run: the old message's buttons are dead
    until = c.quick.running["until"]
    await tap(more)
    await tap(end)
    assert c.quick.running["until"] == until
    await later(31)  # the time jumps past both: no message for an action that is over
    assert c.quick.running is None

    # too short for a message; switched on while it runs; a phone that is gone doesn't disturb it
    n = len(sent)
    await call(hass, "proxon_control", "set_quick_actions", actions=[{**action, "minutes": 3, "notify": "mobile_app_flo"}])
    await call(hass, "proxon_control", "run_quick_action", action=1)
    await later(1)
    await later(3)
    assert len(sent) == n and c.quick.running is None
    await call(hass, "proxon_control", "set_quick_actions", actions=[action])
    await call(hass, "proxon_control", "run_quick_action", action=1)
    await call(hass, "proxon_control", "set_quick_actions", actions=[{**action, "notify": "mobile_app_weg"}])
    await later(27.1)
    assert c.quick.running["told"] == "mobile_app_weg"
    await later(3)
    assert c.quick.running is None and c.data["Intensivlueftung"] == 0


async def test_quick_action_phone_not_in_diagnostics(hass: HomeAssistant, device) -> None:
    from custom_components.proxon_control.diagnostics import async_get_config_entry_diagnostics

    entry = await setup(hass)
    entry.runtime_data.quick.set_actions([{"name": "A", "minutes": 5, "notify": "mobile_app_flos_handy", "steps": [{"item": "Luefterstufe", "value": 4}]}])
    assert "flos_handy" not in str((await async_get_config_entry_diagnostics(hass, entry))["entry"])
