"""Comfort per room and day: hours too cold, too warm and with a window open; a sensor with yesterday's share."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.comfort_days import ComfortDays

from .test_integration import eid, setup


def test_a_day_of_two_rooms() -> None:
    c = ComfortDays()
    start = datetime(2026, 12, 15, 0, 0)
    for i in range(24 * 6):  # every 10 minutes
        now = start + timedelta(minutes=10 * i)
        cold = 6 * 6 <= i < 8 * 6  # the living room 2 h too cold in the morning
        values = {"NBE0Temperatur": 20.0 if cold else 21.6, "NBE0MittelTemperatur": 21.5,
                  "NBE1Temperatur": 23.0, "NBE1MittelTemperatur": 21.0, "NBE1OffsetTemperatur": 0.5}  # 1.5 K over its target: too warm
        c.update(values, [0, 1], {1} if i < 6 else set(), now, 900)
    p = c.point()
    assert p["d"] == "2026-12-15"
    assert p["r"]["0"][1:3] == [2.0, 0.0] and p["r"]["1"][1:4] == [0.0, 23.8, 0.8]  # the first reading counts no time
    c.update({}, [0, 1], set(), datetime(2026, 12, 16, 0, 5), 900)  # the next day closes it
    assert [q["d"] for q in c.days] == ["2026-12-15"] and c.yesterday_share() == round(100 * (1 - 25.8 / 47.6))
    again = ComfortDays()
    again.load(c.dump())
    assert again.days == c.days and again.day == "2026-12-16"
    again.load({"days": [{"x": 1}], "acc": {"0": [1, 2]}})  # broken data: left out
    assert again.days == [] and again.acc == {}


async def test_comfort_sensor(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    sensor = eid(hass, "sensor", "KomfortGestern")
    assert hass.states.get(sensor).state == "unknown"
    entry.runtime_data.comfort_days.days = [{"d": "2026-12-15", "r": {"0": [21.0, 1.2, 0.0, 0.3, 24.0]}}]
    entry.runtime_data.async_update_listeners()
    await hass.async_block_till_done()
    state = hass.states.get(sensor)
    assert state.state == "95" and state.attributes["days"][0]["d"] == "2026-12-15"
