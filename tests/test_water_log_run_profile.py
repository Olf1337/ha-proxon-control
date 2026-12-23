"""Every heating of the hot-water tank (water_log.py) and how the heat pump runs by outdoor temperature (run_profile.py)."""
from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.run_profile import RunProfile
from custom_components.proxon_control.water_log import MAX_EVENTS, WaterLog

from .test_integration import eid, setup

T0 = datetime(2026, 12, 1, 6, 0, tzinfo=UTC)


def tank(mid: float, low: float, pump: bool = False, rod: bool = False) -> dict:
    return {"WarmwasserIstTemperatur": mid, "WarmwasserUntenTemperatur": low, "T300RelaisKompressor": float(pump),
            "T300RelaisHeizstab": float(rod), "LeistungWarmwasserWP": 400.0 if pump else 0.0, "LeistungHeizstab": 1500.0 if rod else 0.0}


def charge(log: WaterLog, start: datetime, minutes: int = 120, rise: float = 10.0) -> datetime:
    """The heat pump alone for so many minutes, then off until the charge is completed."""
    log.update(tank(40, 30), start - timedelta(minutes=5))
    for m in range(0, minutes, 5):
        log.update(tank(40 + rise * m / minutes, 30 + rise * m / minutes, pump=True), start + timedelta(minutes=m), price_ct=30)
    for m in range(0, 16, 5):
        log.update(tank(40 + rise, 30 + rise), start + timedelta(minutes=minutes + m), price_ct=30)
    return start + timedelta(minutes=minutes + 15)


def test_a_charge_with_its_time_temperatures_and_energy() -> None:
    log = WaterLog()
    charge(log, T0)
    [e] = log.events
    assert (e["start"], e["end"]) == (T0.isoformat(), (T0 + timedelta(hours=2)).isoformat())
    assert (e["from"], e["to"], e["low_from"], e["low_to"]) == (40, 50, 30, 40)
    assert (e["pump"], e["rod"], e["wh_pump"], e["wh_rod"], e["ct"], e["cut"]) == (7200, 0, 800.0, 0.0, 24.0, False)
    assert log.current is None


def test_a_short_pause_belongs_to_it_and_the_heater_counts_apart() -> None:
    log = WaterLog()
    steps = [(0, {}), (5, {"pump": True}), (10, {}), (15, {"pump": True, "rod": True}), (25, {"rod": True}), (35, {}), (40, {})]
    for m, on in steps:
        log.update(tank(40, 30, **on), T0 + timedelta(minutes=m))
    assert not log.events and log.running()["rod"] == 1200
    assert log.update(tank(40, 30), T0 + timedelta(minutes=45))
    [e] = log.events
    assert (e["pump"], e["rod"], e["wh_rod"]) == (900, 1200, 500.0)
    assert e["end"] == (T0 + timedelta(minutes=35)).isoformat()


def test_a_try_of_a_minute_is_no_charge() -> None:
    log = WaterLog()
    for m, on in ((0, False), (1, True), (2, False), (13, False)):
        log.update(tank(40, 30, pump=on), T0 + timedelta(minutes=m))
    assert not log.events and log.current is None


def test_not_seen_to_its_end_and_from_its_beginning() -> None:
    log = WaterLog()
    for m in (0, 5, 10):  # already heating at the first reading
        log.update(tank(40 + m / 5, 30, pump=True), T0 + timedelta(minutes=m))
    again = WaterLog()
    again.load(log.dump())
    assert again.dump() == log.dump()
    again.update(tank(42.5, 30, pump=True), T0 + timedelta(minutes=12))  # a short restart: the same charge goes on
    assert again.current["pump"] == 720 and not again.events
    again.update(tank(48, 40, pump=True), T0 + timedelta(hours=3))  # off for hours: the old one is closed where it was last seen
    [e] = again.events
    assert e["cut"] and e["pump"] == 720 and e["end"] == (T0 + timedelta(minutes=12)).isoformat()
    assert again.current["cut"] and again.current["pump"] == 0


def test_the_heat_pump_getting_slower_and_the_last_ones_kept() -> None:
    log, t = WaterLog(), T0
    for _ in range(12):
        t = charge(log, t + timedelta(hours=8))
    assert log.speed() is None
    for _ in range(5):
        t = charge(log, t + timedelta(hours=8), minutes=180)
    assert log.speed() == {"now": 3.3, "before": 5.0, "slower": True}
    for _ in range(MAX_EVENTS):
        t = charge(log, t + timedelta(hours=8))
    assert len(log.events) == MAX_EVENTS and log.speed() == {"now": 5.0, "before": 5.0, "slower": False}


def test_no_module_and_broken_store() -> None:
    log = WaterLog()
    assert not log.update({"WarmwasserIstTemperatur": 40.0}, T0) and log.since is None
    for bad in (None, [], {"events": [{"start": 1}], "current": {"x": 1}, "seen": "no"}, {"events": "x"}):
        log.load(bad)
    assert not log.events and log.current is None


def air(out: float, rpm: float, **more) -> dict:
    return {"T3Frischluft": out, "DrehzahlKompressor": rpm, "Betriebsart": 3, "AktuellerBetrieb": 1, **more}


def run(p: RunProfile, start: datetime, hours: int, out: float, on: int, off: int) -> datetime:
    """So many hours with `on` minutes running and `off` minutes standing in turn (5-minute readings)."""
    for m in range(0, hours * 60 + 1, 5):
        p.update(air(out, 3000 if m % (on + off) < on else 0), start + timedelta(minutes=m))
    return start + timedelta(hours=hours)


def test_through_in_the_cold_and_short_when_mild() -> None:
    p = RunProfile()
    t = run(p, T0, 24, -3.0, 60, 0)
    t = run(p, t + timedelta(hours=1), 24, 5.0, 60, 60)
    run(p, t + timedelta(hours=1), 24, 12.5, 10, 50)
    cold, middle, mild = p.classes()
    assert (cold["t"], cold["h"], cold["share"], cold["starts"], cold["run_min"]) == (-4, 24.0, 100.0, 0, None)
    assert middle["t"] == 4 and middle["share"] == 50 and middle["run_min"] == 60
    assert mild["t"] == 12 and mild["per_day"] == 24 and mild["run_min"] == 10
    assert p.summary() == {"through_below": -2, "short_from": 12}
    again = RunProfile()
    again.load(p.dump())
    assert again.dump() == p.dump() and again.run_hours() == p.run_hours() is not None


def test_only_while_it_may_heat_and_without_gaps() -> None:
    p = RunProfile()
    for more in ({"AktuellerBetrieb": 2}, {"Betriebsart": 0}, {"Betriebsart": 1}):
        for m in (0, 5, 10):
            p.update(air(10, 3000, **more), T0 + timedelta(minutes=m))
    p.update(air(10, 3000), T0 + timedelta(hours=2))
    p.update(air(10, 3000), T0 + timedelta(hours=5))
    assert not p.days and p.classes() == [] and p.run_hours() is None and p.summary() == {"through_below": None, "short_from": None}
    p.load({"days": [{"d": "2026-12-01", "c": {"x": [1, 1, 1]}}, 3, {"d": "2026-12-01", "c": {"-4": [1, 1]}}]})
    assert not p.days


async def test_the_two_sensors(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    data = entry.runtime_data
    charge(data.water_log, T0)
    run(data.run_profile, T0, 8, 5.0, 60, 60)
    data.async_update_listeners()
    await hass.async_block_till_done()
    st = hass.states.get(eid(hass, "sensor", "LetzteWarmwasserLadung"))
    assert st.state == (T0 + timedelta(hours=2)).isoformat() and len(st.attributes["history"]) == 1
    st = hass.states.get(eid(hass, "sensor", "KompressorLaufJeStart"))
    assert float(st.state) > 0 and st.attributes["classes"][0]["t"] == 4
