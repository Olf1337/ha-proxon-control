"""Why the ventilation level, the hot-water target and the cooling are as they are (why.py) and its sensors."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace as NS

from homeassistant.core import HomeAssistant
import pytest

from custom_components.proxon_control import comfort as C
from custom_components.proxon_control import energy as E
from custom_components.proxon_control import legionella as L
from custom_components.proxon_control import why as W
from custom_components.proxon_control.registers import schedule_key

from .test_integration import eid, setup

T0 = datetime(2026, 7, 10, 14, 0, tzinfo=UTC)
BASE = {"Luefterstufe": 2, "IstLuefterstufe": 2, "Betriebsart": 1, "Intensivlueftung": 0, "SollWassertemperatur": 47.0, "T300Betriebsart": 1,
        "GlobalKuehlungFreigabe": 1, "T7Abluft": 25.0, "T3Frischluft": 18.0}


def unit(**data) -> NS:
    """What why.py reads of the coordinator, with nothing at work."""
    return NS(
        data={**BASE, **data}, change_log=NS(events=[]), quick=NS(running=None), trial=NS(run=None), party=NS(active=False, until=None),
        holiday=NS(active=False, back_on_at=None), mold_raised=None, mold=NS(at_risk=list, rooms={}), mold_air=NS(until=None), cool_paused_at=None, cool_dew=NS(margin=None),
        comfort=NS(cooling=NS(settings=C.CoolSettings(), state=C.CoolState()), boost=NS(settings=C.BoostSettings(), state=C.BoostState()),
                   pvcool=NS(state=C.PVCoolState())),
        energy=NS(settings=E.Settings(), state=E.State(), legionella=NS(state=L.State()), surplus_w=lambda: 1850.4, price_ct=lambda: 8.25),
    )


def quick(item: str, value: float, before: float) -> dict:
    return {"name": "Kochen", "until": T0.isoformat(), "set": {item: value}, "before": {item: before}}


def test_nothing_at_work_says_who_set_it() -> None:
    c = unit()
    assert W.fan(c) == W.water(c) == W.cooling(c) == {"reason": "unknown"}
    c.change_log.events = [{"t": "a", "item": "Luefterstufe", "src": "other"}, {"t": "b", "item": "Luefterstufe", "src": "ha"}, {"t": "c", "item": "room1", "src": "ha"}]
    assert W.fan(c) == {"reason": "set", "at": "b", "source": "ha"}


def test_a_unit_without_the_value_has_no_reason() -> None:
    c = unit()
    c.data = {}
    assert W.fan(c) is W.water(c) is W.cooling(c) is None


def test_fan_mold_only_while_its_level_holds() -> None:
    c = unit(Luefterstufe=3)
    c.mold_raised, c.mold = (2, 3), NS(at_risk=lambda: [4], rooms={4: NS(spot_rh=81.6)})
    assert W.fan(c) == {"reason": "mold", "room": 4, "humidity": 82, "back": 2}
    c.data["Luefterstufe"] = 4  # changed by hand meanwhile
    assert W.fan(c)["reason"] == "unknown"


def test_fan_mold_airing_in_eco_comfort() -> None:
    c = unit(Betriebsart=3, Intensivlueftung=1)
    c.mold, c.mold_air = NS(at_risk=lambda: [4], rooms={4: NS(spot_rh=81.6)}), NS(until=T0)
    assert W.fan(c) == {"reason": "mold_air", "room": 4, "humidity": 82, "until": T0.isoformat()}
    c.mold_air.until = None  # a boost by somebody else
    assert W.fan(c)["reason"] == "boost"


def test_fan_night_cooling_and_heat_protection() -> None:
    c = unit(Luefterstufe=3)
    c.comfort.cooling.state = C.CoolState(mode=C.COOLING, saved_level=2, last_change=T0)
    assert W.fan(c) == {"reason": "night_cooling", "back": 2, "inside": 25.0, "outside": 18.0, "since": T0.isoformat()}
    c.comfort.cooling.state.mode = C.PROTECTING
    assert W.fan(c)["reason"] == "unknown"  # protects at level 1
    c.data["Luefterstufe"] = 1
    assert W.fan(c)["reason"] == "heat_protection"


def test_fan_modes_boost_party_and_quick_action() -> None:
    assert W.fan(unit(Betriebsart=0))["reason"] == "off"
    assert W.fan(unit(Betriebsart=3)) == {"reason": "auto"}
    c = unit(Intensivlueftung=1)
    assert W.fan(c)["reason"] == "boost"
    c.party = NS(active=True, until=T0)
    assert W.fan(c) == {"reason": "party", "until": T0.isoformat()}
    c.quick.running = quick("Intensivlueftung", 1, 0)
    assert W.fan(c)["reason"] == "quick"
    c = unit(Luefterstufe=4)
    c.quick.running = quick("Luefterstufe", 4, 2)
    assert W.fan(c) == {"reason": "quick", "name": "Kochen", "until": T0.isoformat(), "back": 2}
    c.data["Luefterstufe"] = 3
    assert W.fan(c)["reason"] == "unknown"
    c = unit(Luefterstufe=1)
    c.holiday = NS(active=True, back_on_at=T0)
    assert W.fan(c) == {"reason": "holiday", "until": T0.isoformat()}


@pytest.mark.parametrize(("hour", "level", "on", "want"), [(20, 3, 1, "schedule"), (20, 2, 1, "unknown"), (20, 3, 0, "unknown"), (12, 3, 1, "unknown"), (1, 3, 1, "unknown")])
def test_fan_weekly_schedule(hour: int, level: int, on: int, want: str) -> None:
    clock = {"UhrMinute": 30, "UhrStunde": hour, "UhrTag": 10, "UhrMonat": 7, "UhrJahr": 26}  # a Friday
    plan = {schedule_key(d, p, f): 0 for d in range(7) for p in range(3) for f in range(5)}
    plan |= {schedule_key(4, 0, f): v for f, v in enumerate((17, 0, 22, 0, 3))}
    why = W.fan(unit(Luefterstufe=level, IstLuefterstufe=level, ZeitprogrammAktiv=on, **clock, **plan))
    assert why["reason"] == want and why.get("until") == ("22:00" if want == "schedule" else None)


def test_schedule_across_midnight_runs_on() -> None:
    clock = {"UhrMinute": 0, "UhrStunde": 2, "UhrTag": 11, "UhrMonat": 7, "UhrJahr": 26}
    plan = {schedule_key(d, p, f): 0 for d in range(7) for p in range(3) for f in range(5)}
    plan |= {schedule_key(4, 1, f): v for f, v in enumerate((21, 0, 6, 0, 2))}
    assert W.fan(unit(ZeitprogrammAktiv=1, **clock, **plan)) == {"reason": "schedule", "until": "06:00"}


def test_hot_water() -> None:
    c = unit(SollWassertemperatur=55.0)
    c.energy.state = E.State(active=E.SOLAR, since=T0, saved_target=47.0)
    assert W.water(c) == {"reason": "solar", "since": T0.isoformat(), "back": 47.0, "value": 1850}
    c.energy.surplus_w = lambda: -200.0  # a cloud: no negative "surplus"
    assert W.water(c)["value"] is None
    c.energy.state.active = E.PRICE
    assert W.water(c)["reason"] == "price" and W.water(c)["value"] == 8.2
    c.data["SollWassertemperatur"] = 50.0  # changed by hand meanwhile
    assert W.water(c)["reason"] == "unknown"
    c.quick.running = quick("SollWassertemperatur", 50, 47)
    assert W.water(c)["reason"] == "quick"
    c.comfort.boost.state = C.BoostState(active=True, since=T0, saved={"SollWassertemperatur": 47.0})
    assert W.water(c) == {"reason": "boost", "limit": 40.0, "since": T0.isoformat(), "back": 47.0}
    c.energy.legionella.state = L.State(active=L.PLAN, since=T0)
    assert W.water(c) == {"reason": "legionella", "kind": "plan", "since": T0.isoformat()}
    c.data["T300Betriebsart"] = 0
    assert W.water(c)["reason"] == "off"
    c.holiday = NS(active=True, back_on_at=None)
    assert W.water(c) == {"reason": "holiday", "until": None}


def test_cooling() -> None:
    c = unit()
    c.comfort.pvcool.state = C.PVCoolState(active=True, since=T0)
    assert W.cooling(c) == {"reason": "solar", "since": T0.isoformat(), "value": 1850}
    assert W.cooling(unit(Betriebsart=2)) == {"reason": "mode"}
    c = unit(GlobalKuehlungFreigabe=0)
    assert W.cooling(c)["reason"] == "off"
    c.cool_paused_at, c.cool_dew = T0, NS(margin=0.6)
    assert W.cooling(c) == {"reason": "dew_point", "until": (T0 + timedelta(minutes=60)).isoformat(), "margin": 0.6}


async def test_sensors_follow_a_real_setup(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    c = entry.runtime_data
    for key, reasons in (("WarumLueftung", W.FAN_REASONS), ("WarumWarmwasser", W.WATER_REASONS), ("WarumKuehlung", W.COOLING_REASONS)):
        st = hass.states.get(eid(hass, "sensor", key))
        assert st is not None and st.state in reasons, key
    c.data = {**c.data, "Betriebsart": 2, "Intensivlueftung": 0, "Luefterstufe": 3, "ZeitprogrammAktiv": 0}
    c.mold_raised = (2, 3)
    c.mold.rooms = {0: NS(flagged=True, spot_rh=83.0)}
    c.async_update_listeners()
    st = hass.states.get(eid(hass, "sensor", "WarumLueftung"))
    assert st.state == "mold" and st.attributes["back"] == 2 and st.attributes["humidity"] == 83


def test_a_savings_test_says_until_when() -> None:
    c = unit(Luefterstufe=1)
    c.trial.run = {"kind": "ventilation", "a": 2.0, "b": 1.0, "set": 1.0, "state": "running", "next": "x", "section": {"end": "noon"}}
    assert W.fan(c) == {"reason": "trial", "until": "noon", "back": 2.0}
    c.data["Luefterstufe"] = 3  # changed by somebody: no longer the test's
    assert W.fan(c)["reason"] == "unknown"
