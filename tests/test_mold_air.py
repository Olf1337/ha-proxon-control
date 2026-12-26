"""Mould watch in ECO Comfort: bursts of boost ventilation (mold_air.py)."""
from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.proxon_control.mold_air import MoldAir
from custom_components.proxon_control.registers import MODE_COMFORT, MODE_WINTER

from .test_comfort import set_raw
from .test_integration import call, setup
from .test_settings_quick import refresh
from .test_v09 import state

T0 = datetime(2026, 1, 10, 10, 0)


def step(a: MoldAir, minutes: float, *, risk: bool = True, eco: bool = True, boost: bool = False, taken: bool = False, duration: float | None = 15) -> bool | None:
    return a.update(T0 + timedelta(minutes=minutes), risk=risk, eco=eco, boost=boost, taken=taken, duration=duration)


def test_a_burst_every_hour() -> None:
    a = MoldAir()
    assert step(a, 0) is True and a.until == T0 + timedelta(minutes=15)
    assert step(a, 10, boost=True) is None
    assert step(a, 15, boost=True) is False and a.until is None
    assert step(a, 59) is None and step(a, 60) is True
    # the unit's own duration is shorter: over, nobody switched it off
    assert step(a, 70, duration=10) is None and step(a, 120, duration=10) is True


def test_a_burst_ends_early() -> None:
    for change in ({"risk": False}, {"eco": False}):
        a = MoldAir()
        step(a, 0)
        assert step(a, 5, boost=True, **change) is False and a.until is None
    # party mode or a quick action took the boost over: left to them
    a = MoldAir()
    step(a, 0)
    assert step(a, 5, boost=True, taken=True) is None and a.until is None and step(a, 20, boost=True) is None


def test_switched_off_by_hand_pauses_until_the_next_morning() -> None:
    a = MoldAir()
    step(a, 0)
    assert step(a, 0.2) is None and a.until  # a reading from before it came on
    step(a, 1, boost=True)
    assert step(a, 5) is None and step(a, 11 * 60) is None
    assert step(a, 21 * 60 - 1) is None and step(a, 21 * 60) is True  # 7 o'clock
    # it never came on: nobody switched it off, the next burst comes as planned
    a = MoldAir()
    step(a, 0)
    assert step(a, 5) is None and a.until is None and step(a, 60) is True


def test_no_burst() -> None:
    for why in ({"risk": False}, {"eco": False}, {"boost": True}, {"taken": True}):
        assert step(MoldAir(), 0, **why) is None
    # at night, and when it would end after 22 o'clock
    assert step(MoldAir(), -3 * 60 - 1) is None and step(MoldAir(), -3 * 60) is True
    assert step(MoldAir(), 11 * 60 + 45) is True and step(MoldAir(), 11 * 60 + 46) is None


async def test_the_unit_airs(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to(datetime(2026, 1, 10, 12, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = await setup(hass)
    c = entry.runtime_data
    assert c.data["Betriebsart"] == MODE_COMFORT
    level = c.data["Luefterstufe"]
    c.mold.at_risk = lambda: [0]
    await refresh(hass, entry)
    assert not c.data["Intensivlueftung"]  # only a hint while the switch is off

    await call(hass, "switch", "turn_on", entity_id=state(hass, "switch", "SchimmelLueften").entity_id)
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 1 and c.data["Luefterstufe"] == level and c.mold_raised is None
    assert state(hass, "switch", "SchimmelLueften").attributes["airing_until"] is not None
    assert state(hass, "sensor", "WarumLueftung").state == "mold_air"

    freezer.tick(timedelta(minutes=16))
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 0 and c.mold_air.until is None
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 0

    # a quick action during a burst: the boost is off after it, not on again
    freezer.tick(timedelta(minutes=45))
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Intensivlueftung"] == 1
    await call(hass, "proxon_control", "run_quick_action", action=1)
    await call(hass, "proxon_control", "stop_quick_action")
    assert c.data["Intensivlueftung"] == 0

    # winter mode: one level more, as before
    set_raw(device, Betriebsart=MODE_WINTER)
    await refresh(hass, entry)
    await refresh(hass, entry)
    assert c.data["Luefterstufe"] == level + 1 and not c.data["Intensivlueftung"]
