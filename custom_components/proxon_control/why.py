"""Why the ventilation level, the hot-water target and the cooling are what they are right now. No Home Assistant imports.

Several automations change the same values (holiday, party, quick actions, night cooling, mould watch, solar surplus, cheap
power, legionella protection, dew point ...). Each keeps its own state; this module only reads it and names the one that is
at work - nothing is decided or written here. An automation counts only while its value still holds: a level changed by
hand meanwhile is "set". Without one: the unit itself, its weekly schedule, or who set it last (from the change log).

Each function returns {"reason": one of its *_REASONS, ...details} or None where the unit doesn't have it. Details: `since`,
`until` (ISO, or HH:MM by the unit's clock), `at` / `source` (when and by whom it was set), `back` (the value afterwards).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from .change_log import differs
from .comfort import COOLING, PROTECTING, PV_MODES
from .cool_dew import PAUSE
from .energy import SOLAR
from .registers import MODE_COMFORT, MODE_OFF
from .schedule import hhmm, running_phase
from .trial import KINDS

FAN_REASONS = ["off", "quick", "trial", "party", "boost", "auto", "holiday", "night_cooling", "heat_protection", "mold", "mold_air", "schedule", "set", "unknown"]
WATER_REASONS = ["holiday", "off", "legionella", "boost", "solar", "price", "quick", "trial", "set", "unknown"]
COOLING_REASONS = ["dew_point", "solar", "mode", "set", "unknown", "off"]

Why = dict[str, Any]


def _iso(t: datetime | None) -> str | None:
    return t.isoformat() if t else None


def _num(data: dict, key: str) -> float | None:
    v = data.get(key)
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _last_set(c: Any, item: str) -> Why:
    """Who set this value last and when, if the change log saw it."""
    for e in reversed(c.change_log.events):
        if e["item"] == item:
            return {"reason": "set", "at": e["t"], "source": e["src"]}
    return {"reason": "unknown"}


def _quick(c: Any, data: dict, item: str) -> Why | None:
    """The quick action running now, while the value it set still holds."""
    run = c.quick.running
    now = _num(data, item)
    if not run or item not in run["set"] or now is None or differs(now, float(run["set"][item])):
        return None
    return {"reason": "quick", "name": run["name"], "until": run.get("until"), "back": run["before"].get(item)}


def _trial(c: Any, data: dict, item: str) -> Why | None:
    """The savings test, while the value it set still holds."""
    r, now = c.trial.run, _num(data, item)
    if r is None or r["state"] != "running" or KINDS[r["kind"]]["key"] != item or now is None or differs(now, float(r["set"])):
        return None
    s = r["section"]
    return {"reason": "trial", "until": s["end"] if s else r["next"], "back": r["a"]}


def _spot(c: Any, room: int) -> int | None:
    """The humidity at the coldest spot of the room's walls."""
    rh = c.mold.rooms[room].spot_rh
    return None if rh is None else round(rh)


def fan(c: Any) -> Why | None:
    """Who chooses the ventilation level."""
    data = c.data or {}
    level, mode = _num(data, "Luefterstufe"), _num(data, "Betriebsart")
    if level is None:
        return None
    if mode == MODE_OFF:
        return {**_last_set(c, "Betriebsart"), "reason": "off"}
    if data.get("Intensivlueftung"):
        if why := _quick(c, data, "Intensivlueftung"):
            return why
        if c.party.active:
            return {"reason": "party", "until": _iso(c.party.until)}
        if c.mold_air.until is not None and (at_risk := c.mold.at_risk()):
            return {"reason": "mold_air", "room": at_risk[0], "humidity": _spot(c, at_risk[0]), "until": _iso(c.mold_air.until)}
        return {**_last_set(c, "Intensivlueftung"), "reason": "boost"}
    if mode == MODE_COMFORT:
        return {"reason": "auto"}
    if c.holiday.active and level == 1:
        return {"reason": "holiday", "until": _iso(c.holiday.back_on_at)}
    if why := _quick(c, data, "Luefterstufe"):
        return why
    cool = c.comfort.cooling
    if (cool.state.mode == COOLING and level == cool.settings.level) or (cool.state.mode == PROTECTING and level == 1):
        return {"reason": "night_cooling" if cool.state.mode == COOLING else "heat_protection", "back": cool.state.saved_level,
                "inside": _num(data, "T7Abluft"), "outside": _num(data, "T3Frischluft"), "since": _iso(cool.state.last_change)}
    raised, rooms = c.mold_raised, c.mold.at_risk()
    if raised is not None and rooms and level == raised[1]:
        return {"reason": "mold", "room": rooms[0], "humidity": _spot(c, rooms[0]), "back": raised[0]}
    phase = running_phase(data) if data.get("ZeitprogrammAktiv") else None
    actual = _num(data, "IstLuefterstufe")
    if phase is not None and phase.level == (level if actual is None else actual):
        return {"reason": "schedule", "until": hhmm(phase.end)}
    return _trial(c, data, "Luefterstufe") or _last_set(c, "Luefterstufe")


def water(c: Any) -> Why | None:
    """Who chooses the hot-water target, or heats the hot water right now."""
    data = c.data or {}
    if _num(data, "SollWassertemperatur") is None:
        return None
    if "T300Betriebsart" in data and not data["T300Betriebsart"]:
        if c.holiday.active:
            return {"reason": "holiday", "until": _iso(c.holiday.back_on_at)}
        return {**_last_set(c, "T300Betriebsart"), "reason": "off"}
    leg, boost, st = c.energy.legionella.state, c.comfort.boost, c.energy.state
    if leg.active:
        return {"reason": "legionella", "kind": leg.active, "since": _iso(leg.since)}
    if boost.state.active:
        return {"reason": "boost", "limit": boost.settings.limit, "since": _iso(boost.state.since),
                "back": boost.state.saved.get("SollWassertemperatur")}
    if st.active and not (st.saved_target is not None and differs(float(data["SollWassertemperatur"]), float(c.energy.settings.store_temp))):
        solar = st.active == SOLAR
        now = c.energy.surplus_w() if solar else c.energy.price_ct()
        return {"reason": "solar" if solar else "price", "since": _iso(st.since), "back": st.saved_target,
                "value": None if now is None or (solar and now < 0) else round(now, 0 if solar else 1)}
    return _quick(c, data, "SollWassertemperatur") or _trial(c, data, "SollWassertemperatur") or _last_set(c, "SollWassertemperatur")


def cooling(c: Any) -> Why | None:
    """Why the heat pump may cool, or not."""
    data = c.data or {}
    released = _num(data, "GlobalKuehlungFreigabe")
    if released is None:
        return None
    if not released:
        if c.cool_paused_at is not None:
            return {"reason": "dew_point", "until": _iso(c.cool_paused_at + PAUSE), "margin": c.cool_dew.margin}
        return {**_last_set(c, "GlobalKuehlungFreigabe"), "reason": "off"}
    if _num(data, "Betriebsart") not in PV_MODES:
        return {"reason": "mode"}
    pv = c.comfort.pvcool.state
    if pv.active:
        now = c.energy.surplus_w()
        return {"reason": "solar", "since": _iso(pv.since), "value": None if now is None or now < 0 else round(now)}
    return _last_set(c, "GlobalKuehlungFreigabe")
