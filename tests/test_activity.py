"""Entries in Home Assistant's "Activity": one event for each thing that happened, made into a sentence when it is shown."""
from __future__ import annotations

import asyncio
from datetime import timedelta

from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_capture_events

from custom_components.proxon_control import activity as A
from custom_components.proxon_control import change_log, logbook
from custom_components.proxon_control.const import DOMAIN

from .test_integration import eid, setup
from .test_units import two


def test_sentences() -> None:
    now = dt_util.utcnow()
    charge = {"kind": "water", "from": 41.2, "to": 52.0, "start": now.isoformat(), "end": (now + timedelta(minutes=48)).isoformat()}
    for data, de, en in (
        ({"kind": "quick_on", "name": "Kochen"}, "Schnellaktion „Kochen“ gestartet", 'Quick action "Kochen" started'),
        (charge, "Warmwasser geladen, 41 auf 52 °C in 48 min", "Hot water heated, 41 to 52 °C in 48 min"),
        ({**charge, "rod": True, "end": (now + timedelta(minutes=125)).isoformat()}, "Warmwasser geladen, 41 auf 52 °C in 2 h 5 min, mit Heizstab",
         "Hot water heated, 41 to 52 °C in 2 h 5 min, with the immersion heater"),
        ({"kind": "filter", "hours": 4380.4}, "Filter gewechselt, nach 4.380 Betriebsstunden", "Filter changed, after 4,380 running hours"),
        ({"kind": "mold", "rooms": ["Bad", "Büro"]}, "Schimmel-Wächter lüftet mehr: Bad, Büro", "Mould watch airs more: Bad, Büro"),
        ({"kind": "changed", "item": "room2", "room": "Bad", "from": 22.0, "to": 22.5}, "Bad Soll: 22 °C auf 22,5 °C geändert, am Gerät oder in der App",
         "Bad target: changed from 22 °C to 22.5 °C, at the unit or in the app"),
        ({"kind": "changed", "item": "Betriebsart", "from": "winter", "to": "eco_comfort"},
         "Betriebsart: Winterbetrieb auf ECO Komfortbetrieb geändert, am Gerät oder in der App",
         "Operating mode: changed from Winter to ECO Comfort, at the unit or in the app"),
        ({"kind": "changed", "item": "E-Heizstab", "from": 0.0, "to": 1.0}, "Heizstab: aus auf an geändert, am Gerät oder in der App",
         "Immersion heater: changed from off to on, at the unit or in the app"),
        ({"kind": "changed", "item": "schedule", "from": None, "to": None}, "Zeiten im Wochenprogramm der Lüftung geändert, am Gerät oder in der App",
         "Times in the ventilation schedule changed, at the unit or in the app"),
        ({"kind": "water"}, "water", "water"), ({"kind": "later"}, "later", "later"),  # incomplete, or from a newer version
    ):
        assert (A.message(data, "de"), A.message(data, "en-GB")) == (de, en)


def test_every_setting_has_its_words() -> None:
    for lang in ("de", "en"):
        assert set(A.ITEMS[lang]) == {*change_log.SETTINGS, "schedule"} and set(A.MODES[lang]) == set(change_log.MODE_KEYS.values())
    assert set(A.TEXT["de"]) == set(A.TEXT["en"]) and set(A.ICONS) <= set(A.TEXT["de"])


async def test_quick_action_party_and_holiday(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c, seen = entry.runtime_data, async_capture_events(hass, A.EVENT_ACTIVITY)
    await c.quick.async_run(0)
    await c.quick.async_stop()
    await c.quick.async_stop()  # nothing runs any more: nothing to say
    await c.party.async_turn_on()
    await c.party.async_turn_off()
    c.holiday.restore_delay = 0
    await c.holiday.async_turn_off()  # wasn't on
    await c.holiday.async_turn_on()
    await c.holiday.async_turn_off()
    await hass.async_block_till_done()
    assert [e.data["kind"] for e in seen] == ["quick_on", "quick_off", "party_on", "party_off", "holiday_on", "holiday_off"]
    unit = dr.async_get(hass).async_get(seen[0].data["device_id"])
    assert (DOMAIN, entry.unique_id) in unit.identifiers and seen[0].data["name"] == "Kochen"


async def test_an_action_that_could_not_start_says_nothing(hass: HomeAssistant, device, monkeypatch) -> None:
    from homeassistant.exceptions import HomeAssistantError

    c, seen = (await setup(hass)).runtime_data, async_capture_events(hass, A.EVENT_ACTIVITY)

    async def refuse(*_a, **_k) -> None:
        raise HomeAssistantError("no")
    monkeypatch.setattr(c, "async_write", refuse)
    with pytest.raises(HomeAssistantError):
        await c.quick.async_run(0)
    assert not seen


async def test_what_the_readings_show(hass: HomeAssistant, device, monkeypatch) -> None:
    """A change at the unit, a filter change, a hot-water charge and a fault; not what Home Assistant changed itself."""
    c, seen = (await setup(hass)).runtime_data, async_capture_events(hass, A.EVENT_ACTIVITY)
    await c.async_write("SollWassertemperatur", 47)
    await c.async_refresh()
    assert not seen
    real, extra = c.api.read, {}
    monkeypatch.setattr(c.api, "read", lambda: {**real(), **extra})
    extra["SollWassertemperatur"] = 51.0
    c._last_target = None
    c.change_log._ours.clear()  # long after the own write
    await c.async_refresh()
    assert [(e.data["kind"], e.data["item"], e.data["to"]) for e in seen] == [("changed", "SollWassertemperatur", 51.0)]
    seen.clear()
    hours = c.filter_log._prev
    c.filter_log._prev = (hours or 0) + 4000
    await c.async_refresh()
    assert [e.data["kind"] for e in seen] == ["filter"]
    seen.clear()
    charge = {"start": "2026-01-01T10:00:00+00:00", "end": "2026-01-01T10:48:00+00:00", "from": 41.0, "to": 52.0, "rod": 0}
    for cut in (True, False):  # one whose beginning wasn't seen isn't told
        c.water_log.events.append({**charge, "cut": cut})
        monkeypatch.setattr(c.water_log, "update", lambda *_a: True)
        await c.async_refresh()
    assert [(e.data["kind"], e.data["to"], e.data["rod"]) for e in seen] == [("water", 52.0, False)]
    seen.clear()
    monkeypatch.setattr(c.water_log, "update", lambda *_a: False)
    faults = [{"Stoerung1": 1}, {"Stoerung1": 1}, {}]
    monkeypatch.setattr(c, "faults", lambda *_a: faults.pop(0) if faults else {})
    for _ in range(3):
        await c.async_refresh()
    assert [e.data["kind"] for e in seen] == ["fault_on", "fault_off"]


async def test_the_mould_watch_is_told_once_a_day(hass: HomeAssistant, device, monkeypatch, freezer) -> None:
    freezer.move_to("2026-12-10 20:00:00+00:00")  # noon in the tests' time zone: an hour later is the same day
    c, seen = (await setup(hass)).runtime_data, async_capture_events(hass, A.EVENT_ACTIVITY)
    monkeypatch.setattr(c.mold, "at_risk", lambda: [0])
    for hours in (0, 1, 24):
        freezer.tick(timedelta(hours=hours))
        await c._mold_boost(True)
        await c._mold_boost(False)
    assert [e.data["kind"] for e in seen] == ["mold", "mold"] and seen[0].data["rooms"] == [A.room(c.data, 0)]


async def test_a_reading_during_our_own_change(hass: HomeAssistant, device, monkeypatch) -> None:
    """The unit is read while a change of ours is still being confirmed: it isn't told as a change at the unit."""
    c, seen = (await setup(hass)).runtime_data, async_capture_events(hass, A.EVENT_ACTIVITY)
    write = c.api.write

    def slow(key, value):
        got = write(key, value)
        asyncio.run_coroutine_threadsafe(c.async_refresh(), hass.loop).result(10)
        return got

    monkeypatch.setattr(c.api, "write", slow)
    await c.async_write("Intensivlueftung", 1)
    assert c.data["Intensivlueftung"] == 1 and not [e for e in seen if e.data["kind"] == "changed"]


@pytest.mark.parametrize("key", ["Intensivlueftung", "ZP0_0_level"])
async def test_a_reading_from_before_our_change_does_not_undo_it(hass: HomeAssistant, device, monkeypatch, key) -> None:
    """The unit was read, then a value was changed, and only then the reading arrives: the change stays."""
    c, seen = (await setup(hass)).runtime_data, async_capture_events(hass, A.EVENT_ACTIVITY)
    c._schedule_read_at = None  # the schedule is read again too
    reads = {name: getattr(c.api, name) for name in ("read", "read_schedule")}
    new = 1.0 if key == "Intensivlueftung" else 4.0
    done = []

    def late(name):
        def read():
            old = reads[name]()
            if key in old and not done:
                done.append(name)
                asyncio.run_coroutine_threadsafe(c.async_write(key, new), hass.loop).result(10)
            return old
        return read

    for name in reads:
        monkeypatch.setattr(c.api, name, late(name))
    data = await c._async_update_data()
    assert done and data[key] == new and c._schedule.get(key, new) == new
    await hass.async_block_till_done()
    assert not [e for e in seen if e.data["kind"] == "changed"]


async def test_shown_under_the_units_name(hass: HomeAssistant, device) -> None:
    first, second = await two(hass)
    hass.config.language = "de"
    found: dict = {}
    logbook.async_describe_events(hass, lambda domain, event, describe: found.update({(domain, event): describe}))
    describe = found[(DOMAIN, A.EVENT_ACTIVITY)]
    said = [describe(Event(A.EVENT_ACTIVITY, {"entry_id": i, "kind": "party_on"})) for i in (first.entry_id, second.entry_id, "gone")]
    assert [s["message"] for s in said] == ["Partymodus gestartet"] * 3 and all(s["icon"] == "mdi:party-popper" for s in said)
    assert said[1]["name"] == "Einliegerwohnung" and said[2]["name"] == "Proxon" and said[0]["name"] != said[1]["name"]


async def test_moving_times_stay_out_of_the_list(hass: HomeAssistant, device) -> None:
    """The time of the last reading and the unit's clock change all the time: Home Assistant's own check leaves them out."""
    from homeassistant.components.logbook.helpers import is_sensor_continuous
    from homeassistant.helpers import entity_registry as er

    await setup(hass)
    for key in ("LetzteAbfrage", "Uhr"):
        entity = eid(hass, "sensor", key)
        assert is_sensor_continuous(hass, er.async_get(hass), entity) and not hass.states.get(entity).attributes["state_class"]
    assert not is_sensor_continuous(hass, er.async_get(hass), eid(hass, "sensor", "LetzteAenderung"))


async def test_the_schedule_is_read_after_a_restart(hass: HomeAssistant, device, monkeypatch) -> None:
    """The first start reads it at once; a restart starts without it, and nothing is told or saved from the reading without it."""
    entry = await setup(hass)
    level = eid(hass, "sensor", "Zeitprogramm0")
    before, c = hass.states.get(level).state, entry.runtime_data
    count = len(er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id))
    c.settings_backup.snapshots.clear()  # the weekly copy is due
    await c.settings_backup._store.async_save({"snapshots": []})
    seen, late, real = async_capture_events(hass, A.EVENT_ACTIVITY), [], type(entry).async_create_background_task

    def background(self, h, coro, name, *args):
        return late.append(coro) if name == "proxon_control weekly schedule" else real(self, h, coro, name, *args)

    monkeypatch.setattr(type(entry), "async_create_background_task", background)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    c = entry.runtime_data
    [reading] = late
    assert not c._schedule and c.data["EinstellungenNachAusfall"] == 0.0 and not c.settings_backup.snapshots
    assert hass.states.get(level).state == "unavailable" and c.data["SollWassertemperatur"]
    await reading
    await hass.async_block_till_done()
    assert hass.states.get(level).state == before and c.settings_backup.snapshots[-1]["schedule"]
    assert len(er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)) == count and not seen
    await c.async_refresh()  # they are added only once
    await hass.async_block_till_done()
