"""Faults over time (fault_log.py) and the bypass watch (bypass_watch.py)."""
from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.bypass_watch import BypassWatch
from custom_components.proxon_control.fault_log import MAX_EVENTS, FaultLog
from custom_components.proxon_control.registers import MODE_SUMMER, MODE_WINTER

from .test_v09 import setup, state

T0 = datetime(2026, 12, 18, 3, 0, tzinfo=UTC)


def test_a_fault_from_its_first_to_its_last_reading() -> None:
    log = FaultLog()
    log.update(T0, {}, {}, [])
    assert log.since == T0.isoformat() and log.events == []
    word = {"Fehlerwort3_61": 1 << 6}
    log.update(T0 + timedelta(minutes=1), word, word, ["sensor_t5"])
    # a standing fault shows only now and then: held without a reading of it, it stays the same fault
    log.update(T0 + timedelta(minutes=2), word, {}, [])
    log.update(T0 + timedelta(minutes=3), {**word, "Fehlerwort0_49": 4}, {"Fehlerwort0_49": 4}, [])
    log.update(T0 + timedelta(minutes=20), {}, {}, [])  # nothing for a while: it ended at its last reading
    (e,) = log.events
    assert e["start"] == (T0 + timedelta(minutes=1)).isoformat() and e["end"] == (T0 + timedelta(minutes=3)).isoformat()
    assert e["words"] == {"Fehlerwort3_61": 64, "Fehlerwort0_49": 4} and e["t300"] == ["sensor_t5"]
    log.update(T0 + timedelta(hours=1), word, word, [])  # a new one
    assert len(log.events) == 2 and log.events[-1]["end"] is None
    again = FaultLog()
    again.load(log.dump())
    assert again.dump() == log.dump()


def test_only_the_last_faults_are_kept() -> None:
    log = FaultLog()
    for i in range(MAX_EVENTS + 5):
        log.update(T0 + timedelta(hours=i), {"Fehlerwort0_2": 1}, {"Fehlerwort0_2": 1}, [])
        log.update(T0 + timedelta(hours=i, minutes=30), {}, {}, [])
    assert len(log.events) == MAX_EVENTS and log.events[0]["start"] == (T0 + timedelta(hours=5)).isoformat()


async def test_the_fault_sensor_says_the_faults_over_time(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    log = entry.runtime_data.fault_log
    log.update(T0, {"Fehlerwort3_61": 2}, {"Fehlerwort3_61": 2}, ["low_pressure"])
    log.update(T0 + timedelta(minutes=30), {}, {}, [])
    log.update(T0 + timedelta(hours=2), {"Fehlerwort0_49": 4}, {"Fehlerwort0_49": 4}, [])
    entry.runtime_data.async_update_listeners()
    await hass.async_block_till_done()
    a = state(hass, "binary_sensor", "Stoerung").attributes
    assert a["history"][0]["unit"] == ["0:49 0x0004"] and a["history"][0]["end"] is None  # newest first
    assert a["history"][1]["t300"] == ["Low pressure"] and a["history"][1]["unit"] == []
    assert a["history_since"]


def air(fresh: float, extract: float, bypass: int, mode: int = MODE_SUMMER, lowest: float = 14.0) -> dict:
    return {"T3Frischluft": fresh, "T7Abluft": extract, "Bypass": bypass, "BypassMinFrischluft": lowest, "Betriebsart": mode}


def run(watch: BypassWatch, values: dict, hours: float, start: datetime) -> datetime:
    t = start
    for _ in range(int(hours * 6)):
        t += timedelta(minutes=10)
        out = watch.update(values, t)
    assert "BypassKlemmt" in out
    return t


def test_bypass_closed_although_it_should_open() -> None:
    w = BypassWatch()
    t = run(w, air(18.0, 25.0, 0), 5, T0)
    assert not w.stuck  # 5 hours aren't enough
    t = run(w, air(18.0, 25.0, 0), 2, t)
    assert w.stuck == "closed" and w.details()["hours_should_open_closed"] >= 6
    # it opens once under these conditions: not stuck
    run(w, air(18.0, 25.0, 1), 0.2, t)
    assert w.stuck is None


def test_bypass_watch_leaves_other_cases_alone() -> None:
    for values in (air(18.0, 25.0, 0, MODE_WINTER),  # winter: the unit keeps it closed
                   air(23.0, 25.0, 0),  # not cooler enough outside
                   air(14.5, 25.0, 0),  # below the bypass's lowest fresh air (+ margin)
                   air(18.0, 22.0, 0)):  # the house isn't warm
        w = BypassWatch()
        run(w, values, 10, T0)
        assert w.stuck is None, values


def test_bypass_open_in_the_cold() -> None:
    w = BypassWatch()
    run(w, air(5.0, 21.0, 1, MODE_WINTER), 1.2, T0)
    assert w.stuck == "open"


async def test_bypass_stuck_sensor(hass: HomeAssistant, device) -> None:
    await setup(hass)
    assert state(hass, "binary_sensor", "BypassKlemmt").state == "off"
