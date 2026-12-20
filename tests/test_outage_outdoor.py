"""Settings after a break (outage.py); the outdoor sensor against the weather service (outdoor_check.py)."""
from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.proxon_control import outdoor_check as OC
from custom_components.proxon_control import settings_backup as SB
from custom_components.proxon_control.outage import OutageCheck

from .test_comfort import set_raw
from .test_integration import call, setup
from .test_v09 import state

T0 = datetime(2026, 12, 1, 0, 0, tzinfo=dt_util.UTC)
VALUES = {"Betriebsart": 1.0, "SollWassertemperatur": 50.0, "ZP0_0_level": 2.0}


async def refresh(hass: HomeAssistant, entry) -> None:
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


def test_only_a_break_with_changed_settings_counts() -> None:
    o = OutageCheck()
    assert o.update(VALUES, [], T0) is None
    # a short gap (a restart): not checked, even with a change
    assert o.update({**VALUES, "SollWassertemperatur": 45.0}, [], T0 + timedelta(minutes=2)) is None
    # a long one without a change: nothing
    assert o.update({**VALUES, "SollWassertemperatur": 45.0}, [], T0 + timedelta(minutes=30)) is None and o.found is None
    # a long one with a change: the settings from before, as a snapshot
    before = o.update(VALUES, [], T0 + timedelta(hours=2))
    assert before is not None and before["kind"] == "outage" and before["values"]["SollWassertemperatur"] == 45.0
    assert o.found is not None and o.found["snapshot"] == before["t"]
    assert [d["item"] for d in o.changes(before, VALUES)] == ["SollWassertemperatur"]
    # a change made later is not the break's
    assert [d["item"] for d in o.changes(before, {**VALUES, "Betriebsart": 2.0})] == ["SollWassertemperatur"]
    # set back by hand: the report ends
    assert o.changes(before, {**VALUES, "SollWassertemperatur": 45.0}) == [] and o.found is None


def test_a_slow_query_interval_needs_a_longer_break() -> None:
    o = OutageCheck()
    o.update(VALUES, [], T0)
    assert o.update({**VALUES, "SollWassertemperatur": 45.0}, [], T0 + timedelta(minutes=10), interval=600) is None


def test_kept_across_restarts() -> None:
    o = OutageCheck()
    o.update(VALUES, [], T0)
    o.update({**VALUES, "SollWassertemperatur": 45.0}, [], T0 + timedelta(hours=1))
    again = OutageCheck()
    again.load(o.dump())
    assert again.found == o.found and again.last == o.last and again.last_t == o.last_t
    again.load({"found": {"off": 1}})  # broken: ignored
    assert again.found == o.found


async def test_settings_after_a_break_put_back_or_kept(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    assert state(hass, "binary_sensor", "EinstellungenNachAusfall").state == "off"
    water = c.data["SollWassertemperatur"]
    # the unit was gone for half an hour; afterwards its water target is lower
    c.outage.last_t = dt_util.utcnow() - timedelta(minutes=30)
    set_raw(device, SollWassertemperatur=int((water - 5) * 10))
    await refresh(hass, entry)
    st = state(hass, "binary_sensor", "EinstellungenNachAusfall")
    assert st.state == "on" and [d["item"] for d in st.attributes["changes"]] == ["SollWassertemperatur"]
    snap = c.settings_backup.get(st.attributes["snapshot"])
    assert snap is not None and snap["kind"] == "outage" and snap["values"]["SollWassertemperatur"] == water
    await call(hass, "proxon_control", "restore_settings", time=snap["t"])
    await refresh(hass, entry)
    assert state(hass, "binary_sensor", "EinstellungenNachAusfall").state == "off" and c.outage.found is None
    # again, and this time it is fine as it is
    c.outage.last_t = dt_util.utcnow() - timedelta(minutes=30)
    set_raw(device, SollWassertemperatur=int((water - 5) * 10))
    await refresh(hass, entry)
    assert state(hass, "binary_sensor", "EinstellungenNachAusfall").state == "on"
    await call(hass, "proxon_control", "keep_settings")
    await refresh(hass, entry)
    assert state(hass, "binary_sensor", "EinstellungenNachAusfall").state == "off"
    assert SB.diff(c.settings_backup.snapshots[-1], c.data)  # the snapshot stays, to put back later


def _hours(check: OC.OutdoorCheck, day: float, night: float, other: float, n: int = 48) -> None:
    for i in range(n + 1):  # an hour is counted when the next one begins
        t = T0 + timedelta(hours=i)
        d = day if t.hour in OC.DAY else night if t.hour in OC.NIGHT else other
        check.update({"T3Frischluft": 5.0 + d, "DrehzahlZuluft": 1200}, 5.0, t)


def test_outdoor_sensor_fine_sunny_or_off() -> None:
    c = OC.OutdoorCheck()
    _hours(c, 1.0, 0.5, 0.5)
    assert c.reason is None and c.details()["hours"] == 48
    c = OC.OutdoorCheck()
    _hours(c, 8.0, 0.5, 2.0)
    assert c.reason == "sun" and c.details()["difference_day"] == 8.0
    c = OC.OutdoorCheck()
    _hours(c, -5.0, -5.0, -5.0)
    assert c.reason == "off" and c.details()["difference"] == -5.0
    c = OC.OutdoorCheck()
    _hours(c, -5.0, -5.0, -5.0, n=20)  # not enough hours yet
    assert c.reason is None


def test_outdoor_sensor_not_while_the_fans_stand_or_without_weather() -> None:
    c = OC.OutdoorCheck()
    for i in range(50):
        t = T0 + timedelta(hours=i)
        assert c.update({"T3Frischluft": 20.0, "DrehzahlZuluft": 0}, 5.0, t) == {"AussenfuehlerAbweichung": False}
        c.update({"T3Frischluft": 20.0}, None, t + timedelta(minutes=30))
    assert c.hours == [] and c.update({}, 5.0, T0) == {}


async def test_outdoor_sensor_with_a_weather_entity(hass: HomeAssistant, device) -> None:
    hass.states.async_set("weather.home", "sunny", {"temperature": 50, "temperature_unit": "°F"})
    entry = await setup(hass)
    c = entry.runtime_data
    assert c.weather_temperature(c.data) == 10.0
    st = state(hass, "binary_sensor", "AussenfuehlerAbweichung")
    assert st.state == "off" and st.attributes["weather"] == "weather.home"
    hass.states.async_set("weather.home", "sunny", {"temperature": "x"})
    assert c.weather_temperature(c.data) is None
