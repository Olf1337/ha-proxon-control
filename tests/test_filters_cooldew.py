"""Filter changes over time (filter_log.py) and cooling near the dew point (cool_dew.py)."""
from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.cool_dew import PAUSE, CoolDew
from custom_components.proxon_control.filter_log import FilterLog

from .test_integration import call, eid, setup

T0 = datetime(2026, 7, 10, 14, 0, tzinfo=UTC)


def test_a_filter_change_is_a_drop_of_its_hours() -> None:
    log = FilterLog()
    assert not log.update(4000.0, T0) and not log.update(4010.0, T0 + timedelta(hours=10))
    assert log.update(2.0, T0 + timedelta(hours=11))  # reset at the panel
    assert log.events == [{"t": (T0 + timedelta(hours=11)).isoformat(), "hours": 4010.0}]
    assert not log.update(1.5, T0 + timedelta(hours=12))  # a small step back isn't one
    again = FilterLog()
    again.load(log.dump())
    assert again.dump() == log.dump()


def cooling(supply: float, dew: float, on: bool = True) -> dict:
    return {"T1Zuluft": supply, "Taupunkt": dew, "Kuehlbetrieb4Wegeventil": 1 if on else 0, "DrehzahlKompressor": 2500 if on else 0}


def test_close_to_the_dew_point_for_half_an_hour() -> None:
    w = CoolDew()
    t = T0
    for _ in range(6):  # close from the first reading on, 25 minutes later: not yet
        t += timedelta(minutes=5)
        w.update(cooling(16.5, 16.0), t)
    assert not w.risk
    t += timedelta(minutes=5)  # 30 minutes
    assert w.update(cooling(16.5, 16.0), t) == {"KuehlTaupunkt": True} and w.margin == 0.5
    w.update(cooling(17.0, 16.0), t + timedelta(minutes=1))  # 1 K: not clear yet
    assert w.risk
    w.update(cooling(18.5, 16.0), t + timedelta(minutes=2))  # 2.5 K: clear
    assert not w.risk


def test_not_while_heating_or_far_away() -> None:
    w = CoolDew()
    for i in range(12):
        w.update(cooling(16.5, 16.0, on=False), T0 + timedelta(minutes=5 * i))
        assert not w.risk
    for i in range(12):
        w.update(cooling(20.0, 16.0), T0 + timedelta(hours=2, minutes=5 * i))
        assert not w.risk


async def test_the_protection_pauses_the_cooling(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "KuehlTaupunktSchutz"))
    await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "GlobalKuehlungFreigabe"))
    c.cool_dew.risk = True  # as after half an hour close to the dew point
    await c._cool_protect({**c.data, "GlobalKuehlungFreigabe": 1})
    assert c.data["GlobalKuehlungFreigabe"] == 0 and c._cool_paused_at is not None
    c.cool_dew.risk = False
    c._cool_paused_at -= PAUSE  # the hour is over: back on
    await c._cool_protect(dict(c.data))
    assert c.data["GlobalKuehlungFreigabe"] == 1 and c._cool_paused_at is None
