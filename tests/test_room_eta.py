"""When a room below its target will be warm: from its rise now, else from its own learned warm-up rate while its panel heats."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.room_eta import RoomEta

from .test_integration import eid, setup

T0 = datetime(2026, 12, 17, 6, 0)


def room(temp: float, target: float = 21.0, heats: bool = False) -> dict:
    return {"NBE0Temperatur": temp, "NBE0MittelTemperatur": target, "NBE0PTC": 1.0 if heats else 0.0, "NBE0Heizt": 1.0 if heats else 0.0}


def test_from_the_rise_now() -> None:
    e = RoomEta()
    out = {}
    for i in range(5):  # 0.6 K an hour, read every 10 minutes
        out = e.update(room(19.0 + 0.1 * i), T0 + timedelta(minutes=10 * i))
    assert out["NBE0WarmUm"] == T0 + timedelta(minutes=40) + timedelta(hours=1.6 / 0.6)  # 0.6 K an hour, 1.6 K left
    assert RoomEta().update(room(19.0), T0)["NBE0WarmUm"] is None  # one reading: nothing measured yet
    e2 = RoomEta()
    for i in range(4):
        out = e2.update(room(19.0 + 0.2 * i), T0 + timedelta(minutes=10 * i))  # 1.2 K an hour
    eta = out["NBE0WarmUm"]
    assert eta is not None and abs((eta - (T0 + timedelta(minutes=30))).total_seconds() / 60 - 70) < 3  # 1.4 K left: 70 min
    assert e2.details(0)["rise_per_hour"] == 1.2


def test_not_rising_at_target_or_too_far() -> None:
    e = RoomEta()
    for i in range(6):
        out = e.update(room(19.0), T0 + timedelta(minutes=10 * i))  # not warming, panel not heating
    assert out["NBE0WarmUm"] is None
    assert RoomEta().update(room(20.95), T0)["NBE0WarmUm"] is None  # at the target
    e2 = RoomEta()
    for i in range(4):
        out = e2.update(room(15.0 + 0.02 * i), T0 + timedelta(minutes=20 * i))  # 6 K at 0.06 K an hour: far beyond 8 hours
    assert out["NBE0WarmUm"] is None


def test_learns_its_rate_and_uses_it_while_the_panel_heats() -> None:
    e = RoomEta()
    for i in range(13):  # 19.0 -> 21.0 in two hours: 1 K an hour
        e.update(room(min(19.0 + i * 2 / 12, 21.0), heats=True), T0 + timedelta(minutes=10 * i))
    assert e.learned[0] == 1.0
    # the next morning: the panel heats, nothing measurable yet - the learned rate gives the time
    t1 = T0 + timedelta(days=1)
    out = e.update(room(19.5, heats=True), t1)
    assert out["NBE0WarmUm"] == t1 + timedelta(hours=1.5)
    # not heating and not rising: no guess
    assert RoomEta().update(room(19.5), t1)["NBE0WarmUm"] is None
    # kept across restarts; nonsense is dropped
    e2 = RoomEta()
    e2.load({**e.dump(), "3": 99.0, "x": 1.0})
    assert e2.learned == {0: 1.0}


async def test_sensor_per_room(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    state = hass.states.get(eid(hass, "sensor", "NBE0WarmUm"))
    assert state is not None and state.attributes["device_class"] == "timestamp"
    entry.runtime_data.room_eta.learned = {0: 0.8}
    assert entry.runtime_data._runtime_dump()["_room_eta"] == {"0": 0.8}
