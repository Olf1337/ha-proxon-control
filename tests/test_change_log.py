"""Who changed what at the unit (change_log.py)."""
from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.change_log import MAX_EVENTS, ChangeLog
from custom_components.proxon_control.registers import MODE_COMFORT, MODE_WINTER

from .test_v09 import call, eid, setup, state

T0 = datetime(2026, 12, 18, 18, 0, tzinfo=UTC)
BASE = {"Betriebsart": MODE_COMFORT, "Luefterstufe": 2, "SollWassertemperatur": 50.0, "Intensivlueftung": 0,
        "NBE0MittelTemperatur": 21.0, "NBE1MittelTemperatur": 20.0, "NBE1OffsetTemperatur": 0.0, "ZP0_0_level": 2}


def test_changes_and_who_made_them() -> None:
    log = ChangeLog()
    assert not log.update(BASE, T0, [0, 1])  # the first reading only sets the start
    assert log.since == T0.isoformat()
    # somebody at the room panel: room 1 two degrees warmer (its offset)
    assert log.update({**BASE, "NBE1OffsetTemperatur": 2.0}, T0 + timedelta(minutes=1), [0, 1])
    # Home Assistant: the water target and the mode, written by the integration
    log.wrote(["SollWassertemperatur"], T0 + timedelta(minutes=2))
    log.wrote(["Betriebsart"], T0 + timedelta(minutes=2))
    log.update({**BASE, "NBE1OffsetTemperatur": 2.0, "SollWassertemperatur": 47.0, "Betriebsart": MODE_WINTER}, T0 + timedelta(minutes=3), [0, 1])
    e = log.events
    assert [x["item"] for x in e] == ["room1", "Betriebsart", "SollWassertemperatur"]
    assert e[0] == {"t": (T0 + timedelta(minutes=1)).isoformat(), "item": "room1", "from": 20.0, "to": 22.0, "src": "other"}
    assert e[2]["src"] == "ha" and e[2]["from"] == 50.0 and e[2]["to"] == 47.0
    assert e[1]["src"] == "ha" and e[1]["from"] == "eco_comfort" and e[1]["to"] == "winter"
    again = ChangeLog()
    again.load(log.dump())
    assert again.dump() == log.dump()


def test_old_writes_and_tiny_steps_dont_count() -> None:
    log = ChangeLog()
    log.update(BASE, T0)
    log.wrote(["Luefterstufe"], T0)
    log.update({**BASE, "Luefterstufe": 3}, T0 + timedelta(minutes=10))  # long after the write: not Home Assistant's
    log.update({**BASE, "Luefterstufe": 3, "SollWassertemperatur": 50.01}, T0 + timedelta(minutes=11))  # rounding
    assert [(x["item"], x["src"]) for x in log.events] == [("Luefterstufe", "other")]


def test_boost_ending_by_itself_and_the_schedule() -> None:
    log = ChangeLog()
    log.update({**BASE, "Intensivlueftung": 1}, T0)
    log.update(BASE, T0 + timedelta(minutes=30))  # its timer ran out
    log.update({**BASE, "ZP0_0_level": 3}, T0 + timedelta(minutes=31))
    assert [(x["item"], x["from"], x["to"]) for x in log.events] == [("schedule", None, None)]


def test_only_the_last_changes_are_kept() -> None:
    log = ChangeLog()
    log.update(BASE, T0)
    for i in range(MAX_EVENTS + 3):
        log.update({**BASE, "Luefterstufe": 1 + i % 2}, T0 + timedelta(minutes=i + 1))
    assert len(log.events) == MAX_EVENTS


async def test_a_change_from_home_assistant_shows_on_the_sensor(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "SollWassertemperatur"), value=44)
    await coord.async_refresh()
    await hass.async_block_till_done()
    s = state(hass, "sensor", "LetzteAenderung")
    first = s.attributes["history"][0]
    assert first["item"] == "SollWassertemperatur" and first["src"] == "ha" and first["to"] == 44.0
    assert s.state not in ("unknown", "unavailable")
