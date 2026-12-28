"""Savings test: does another ventilation level, hot-water target or the night setback save anything in this house?

The unit changes between the setting of now ("a") and the one to try ("b") at noon, in sections of the same length, so both
meet the same weather. Each section gives one point: electricity per day, outdoor temperature and what it cost in comfort.
At the end the old value goes back, and a straight line through the points (electricity = base + slope x outdoor temperature
+ difference of b) says what b saves, with its 95 % range. If zero lies within that range there is no clear difference.

A section is one point however many days it has: its days hang together (the house and the tank store heat). Its first hours
(`settle`) aren't counted. A section that was disturbed (holiday, party, a fault, legionella heating ...) or that was hardly
seen is done again. A value changed by somebody meanwhile ends the test and stays. Mould risk ends it as well when b
ventilates less. The legionella protection is never touched.
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
import logging
import math
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .change_log import differs
from .comfort import COOLING, PROTECTING
from .const import DOMAIN
from .registers import MODE_COMFORT, MODE_SUMMER, MODE_WINTER, ROOM_COUNT

_LOGGER = logging.getLogger(__name__)

# kind -> the unit's value, its range, days a section has, sections, hours at a section's start that don't count
KINDS: dict[str, dict[str, Any]] = {
    "ventilation": {"key": "Luefterstufe", "min": 1, "max": 4, "len": 1, "sections": 16, "settle": 3, "more": 8},
    "water": {"key": "SollWassertemperatur", "min": 40, "max": 55, "len": 3, "sections": 8, "settle": 24, "more": 4},
    "night": {"key": "NachtabsenkungAktiv", "min": 0, "max": 1, "len": 1, "sections": 16, "settle": 3, "more": 8},
}
# the night setback's temperature and times: another one of these midway, and the days don't belong together any more
NIGHT_KEYS = ("NachtabsenkungTemperatur", "NachtabsenkungStartH", "NachtabsenkungStartM", "NachtabsenkungEndeH", "NachtabsenkungEndeM")
TOO_WARM = 15.0  # outdoor temperature from which there is hardly any heating a night setback could save
STATES = ["off", "waiting", "running", "paused", "done", "ended"]
NOON = time(12, 0)
SEEN_SHARE = 0.75  # of a section's counted hours have to be seen
LATE = timedelta(hours=3)  # a change that couldn't be made this long after noon waits for the next noon
GRACE = timedelta(minutes=10)  # after a disturbance or a write: others put their values back, the unit takes it over
CHANGED_AFTER = timedelta(minutes=2)  # another value for this long: somebody changed it
RETRY = timedelta(minutes=5)
SAVE_EVERY = timedelta(minutes=2)
MAX_GAP_SECONDS = 15 * 60
MIN_SIDE = 3  # points needed on each side
# Student's t, two-sided 95 %, by degrees of freedom
T95 = (12.71, 4.30, 3.18, 2.78, 2.57, 2.45, 2.36, 2.31, 2.26, 2.23, 2.20, 2.18, 2.16, 2.14, 2.13, 2.12, 2.11, 2.10, 2.09, 2.09)
SIDE_VALUES = ("co2", "room", "shower", "panel_h")


def _num(values: dict, key: str) -> float | None:
    v = values.get(key)
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def evaluate(points: list[dict[str, Any]]) -> dict[str, Any] | None:
    """What b uses more (+) or less (-) than a, in kWh a day at the same outdoor temperature, and how sure that is.
    None with too few points."""
    sides = {s: [p for p in points if p["side"] == s] for s in "ab"}
    if min(len(v) for v in sides.values()) < MIN_SIDE:
        return None
    # within each side: the slope both share (the same as the regression with a term for the side)
    use_t = all(p.get("t") is not None for p in points)
    mean = {s: (_mean([p["t"] for p in v]) if use_t else 0.0, _mean([p["kwh"] for p in v])) for s, v in sides.items()}
    dev = [((p["t"] if use_t else 0.0) - mean[p["side"]][0], p["kwh"] - mean[p["side"]][1]) for p in points]
    stt, sty = sum(x * x for x, _ in dev), sum(x * y for x, y in dev)
    if stt / len(points) < 0.25:  # hardly any change of the weather: no slope to be had from it
        use_t, stt, sty = False, 0.0, 0.0
    slope = sty / stt if use_t else 0.0
    dt = mean["b"][0] - mean["a"][0]
    diff = mean["b"][1] - mean["a"][1] - slope * dt
    df = len(points) - (3 if use_t else 2)
    var = sum((y - slope * x) ** 2 for x, y in dev) / df
    se = math.sqrt(var * (1 / len(sides["a"]) + 1 / len(sides["b"]) + (dt * dt / stt if use_t else 0.0)))
    range_ = (T95[df - 1] if df <= len(T95) else 2.0) * se
    out: dict[str, Any] = {"diff": round(diff, 2), "range": round(range_, 2), "clear": abs(diff) > range_ and abs(diff) >= 0.05,
                           "slope": round(slope, 3), "n": len(points)}
    if use_t:
        t_mid = _mean([p["t"] for p in points])
        out["t"] = round(t_mid, 1)
        out["a"] = round(mean["a"][1] + slope * (t_mid - mean["a"][0]), 2)
    else:
        out["a"] = round(mean["a"][1], 2)
    out["b"] = round(out["a"] + diff, 2)
    for k in SIDE_VALUES:
        pair = [[p[k] for p in sides[s] if p.get(k) is not None] for s in "ab"]
        if all(len(v) >= MIN_SIDE for v in pair):
            out[k] = [round(_mean(v), 1) for v in pair]
    return out


def next_noon(now: datetime) -> datetime:
    """The next 12 o'clock after `now` (local time, as `now` is)."""
    noon = datetime.combine(now.date(), NOON, now.tzinfo)
    return noon if noon > now else datetime.combine(now.date() + timedelta(days=1), NOON, now.tzinfo)


def risks_mold(kind: str, a: float, b: float) -> bool:
    """Whether b makes mould more likely than a: less ventilation, or colder rooms at night."""
    return (kind == "ventilation" and b < a) or (kind == "night" and b > a)


def disturbed(c: Any, kind: str, max_target: float = 60.0) -> str | None:
    """What keeps this kind of test from saying anything right now, or None."""
    data = c.data or {}
    if c.read_only:
        return "read_only"
    if c.held:
        return "held"
    if c.faults():
        return "fault"
    if c.holiday.active:
        return "holiday"
    if c.party.active:
        return "party"
    if kind in ("ventilation", "night"):
        mode = _num(data, "Betriebsart")
        if kind == "night" and mode not in (MODE_WINTER, MODE_COMFORT):
            return "no_heating"
        if kind == "ventilation" and mode not in (MODE_SUMMER, MODE_WINTER):
            return "mode"
        if kind == "ventilation" and data.get("ZeitprogrammAktiv"):
            return "schedule"
        if c.comfort.cooling.state.mode in (COOLING, PROTECTING):
            return "cooling"
        return "mold" if c.mold_raised is not None else None
    if not data.get("T300Betriebsart"):
        return "water_off"
    if c.energy.state.active or c.energy.settings.solar_on or c.energy.settings.price_on:
        return "surplus"
    if c.comfort.boost.state.active:
        return "boost"
    if c.energy.legionella.state.active or (_num(data, "WarmwasserIstTemperatur") or 0.0) > max_target + 4:
        return "legionella"  # also the unit's own function, seen by the temperature, until the tank has cooled down again
    return None


class Trial:
    def __init__(self, hass: HomeAssistant, coordinator: Any, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry_id}.trial")
        # kind, a, b, set (the value it holds now), sections, points, section, next (ISO: a section may begin from then on),
        # state (running, done, ended), why, repeats, extended, begun, end
        self.run: dict[str, Any] | None = None
        self.back: dict[str, Any] | None = None  # the old value still to be put back: key, set, to
        self.last: dict[str, Any] | None = None  # the last finished one, in short
        self.why: str | None = None  # what disturbs it right now
        self._disturbed_at: datetime | None = None
        self._wrote_at: datetime | None = None
        self._tried_at: datetime | None = None
        self._other_since: datetime | None = None
        self._seen: datetime | None = None
        self._saved_at: datetime | None = None
        self._busy = False

    # ---- kept on disk ----
    async def async_load(self) -> None:
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            run = stored.get("run")
            if isinstance(run, dict) and run.get("kind") in KINDS and isinstance(run.get("points"), list):
                self.run = run
            self.back, self.last = stored.get("back"), stored.get("last")
        elif self.coordinator.entry.unique_id == "demo":  # the demo shows a finished one
            from .demo import demo_trial

            self.run = demo_trial(dt_util.now())

    def _dump(self) -> dict[str, Any]:
        return {"run": self.run, "back": self.back, "last": self.last}

    async def async_save(self) -> None:
        self._saved_at = dt_util.utcnow()
        await self._store.async_save(self._dump())

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        return self.coordinator.async_add_listener(self._updated)

    @callback
    def _updated(self) -> None:
        if (self.active or self.back) and not self._busy and self.coordinator.last_update_success and self.hass.is_running:
            self._busy = True
            self.coordinator.entry.async_create_background_task(self.hass, self._background(), "proxon savings test")

    async def _background(self) -> None:
        try:
            await self._check(dt_util.now())
        finally:
            self._busy = False

    # ---- what it is doing ----
    @property
    def active(self) -> bool:
        return self.run is not None and self.run["state"] == "running"

    @property
    def holds(self) -> bool:
        """The unit runs with the value to try at the moment (not the usual one)."""
        r = self.run
        return bool(self.back) or (r is not None and self.active and differs(float(r["set"]), float(r["a"])))

    @property
    def status(self) -> str:
        if self.run is None:
            return "off"
        if not self.active:
            return str(self.run["state"])
        return "paused" if self.why else "running" if self.run["section"] else "waiting"

    def blocker(self, kind: str) -> str | None:
        """Why a test of this kind can't begin now, or None."""
        if self.run is not None and self.run["state"] == "running":
            return "running"
        if self.back:
            return "putting_back"
        if _num(self.coordinator.data or {}, KINDS[kind]["key"]) is None:
            return "missing"
        why = disturbed(self.coordinator, kind)
        if why is None and self.coordinator.quick.running:
            return "quick"
        if why is None and kind == "night":
            if None in (night := self._night()):
                return "missing"
            if night[1:3] == night[3:]:
                return "no_night"
            if (_num(self.coordinator.data or {}, "T3Frischluft") or 0.0) >= TOO_WARM:
                return "too_warm"
        return "mold" if why is None and kind != "water" and self.coordinator.mold.at_risk() else why

    def _night(self) -> list[float | None]:
        return [_num(self.coordinator.data or {}, k) for k in NIGHT_KEYS]

    def attributes(self) -> dict[str, Any]:
        c, data = self.coordinator, self.coordinator.data or {}
        out: dict[str, Any] = {"kinds": {
            k: {"now": _num(data, d["key"]), "min": d["min"], "max": d["max"], "len": d["len"], "sections": d["sections"], "more": d["more"],
                "blocker": self.blocker(k)}
            for k, d in KINDS.items() if _num(data, d["key"]) is not None}, "last": self.last}
        if (r := self.run) is None:
            return out
        section = r["section"]
        return {**out, "kind": r["kind"], "a": r["a"], "b": r["b"], "len": KINDS[r["kind"]]["len"], "sections": r["sections"],
                "side": section["side"] if section else None, "since": section["start"] if section else None,
                "next": section["end"] if section else r["next"], "why": self.why or r.get("why"), "repeats": r["repeats"],
                "extended": r["extended"], "begun": r["begun"], "end": r.get("end"), "points": [dict(p) for p in r["points"]],
                "result": evaluate(r["points"]) if not self.active else None,
                "price_ct": c.energy.price_ct()}

    # ---- begin, end, decide ----
    async def async_begin(self, kind: str, b: float) -> None:
        if why := self.blocker(kind):
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="trial_blocked", translation_placeholders={"reason": why})
        k = KINDS[kind]
        a = _num(self.coordinator.data or {}, k["key"])
        if a is None or not k["min"] <= b <= k["max"] or not float(b).is_integer() or not differs(a, float(b)):
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="trial_value",
                                     translation_placeholders={"min": str(k["min"]), "max": str(k["max"])})
        now = dt_util.now()
        self.run = {"kind": kind, "a": a, "b": float(b), "set": a, "sections": k["sections"], "points": [], "section": None,
                    "next": next_noon(now).isoformat(), "state": "running", "why": None, "repeats": 0, "extended": False,
                    "begun": now.isoformat(), "night": self._night() if kind == "night" else None}
        self.why = self._disturbed_at = self._wrote_at = self._tried_at = self._other_since = self._seen = None
        await self._changed()

    async def async_stop(self) -> None:
        """Ends it now without a result: the old value back, unless somebody changed it."""
        if self.run is None:
            return
        self._put_back()
        self.run = self._tried_at = None
        await self._changed()
        await self._try_back(dt_util.now())

    async def async_finish(self, choice: str) -> None:
        """After the result: keep "a" or "b", or "extend" it once."""
        r = self.run
        if r is None or r["state"] == "running" or (choice == "extend" and (r["extended"] or r["state"] != "done")):
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="trial_no_result")
        k = KINDS[r["kind"]]
        if choice == "extend":
            now = _num(self.coordinator.data or {}, k["key"])
            if why := self.blocker(r["kind"]):
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="trial_blocked", translation_placeholders={"reason": why})
            if now is None or differs(now, float(r["a"])):  # another setting than the test's: its points wouldn't fit
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="trial_changed")
            if r.get("night") and r["night"] != self._night():
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="trial_changed")
            r.update(sections=r["sections"] + k["more"], extended=True, state="running", why=None, end=None, set=r["a"], repeats=0,
                     next=next_noon(dt_util.now()).isoformat())
        else:
            if choice == "b":
                await self.coordinator.async_write(k["key"], float(r["b"]))
                self.back = None  # it stays now
            self.last = {"kind": r["kind"], "a": r["a"], "b": r["b"], "kept": choice if r["state"] == "done" else None,
                          "end": r.get("end"), "result": evaluate(r["points"])}
            self.run = None
        await self._changed()

    async def _changed(self) -> None:
        await self.async_save()
        self.coordinator.async_update_listeners()

    def _put_back(self) -> None:
        r = self.run
        if r is not None and r["state"] == "running" and differs(float(r["set"]), float(r["a"])):
            self.back = {"key": KINDS[r["kind"]]["key"], "kind": r["kind"], "set": r["set"], "to": r["a"]}

    async def _try_back(self, now: datetime) -> None:
        """The old value back: not while holiday mode or another automation holds the value, and again until it worked."""
        if (b := self.back) is None or (self._tried_at is not None and now - self._tried_at < RETRY):
            return
        why = disturbed(self.coordinator, b["kind"])
        # nothing else ever sets the night setback: there only "read only" and the pause are in the way
        waits = ("read_only", "held") if b["kind"] == "night" else ("holiday", "read_only", "held", "cooling", "mold", "surplus", "boost")
        if why in waits or self._quick(b["key"]):
            self._disturbed_at = now
            return
        if self._disturbed_at is not None and now - self._disturbed_at < GRACE:
            return
        value = _num(self.coordinator.data or {}, b["key"])
        if value is not None and not differs(value, float(b["set"])):
            self._tried_at = now
            try:
                await self.coordinator.async_write(b["key"], float(b["to"]))
            except HomeAssistantError as err:
                _LOGGER.warning("Savings test: putting %s back failed, trying again: %s", b["key"], err)
                return
        elif value is None:
            return
        self.back = self._tried_at = None
        await self._changed()

    def _quick(self, key: str) -> bool:
        run = self.coordinator.quick.running
        return bool(run and key in run["set"])

    # ---- every reading ----
    async def _check(self, now: datetime) -> None:
        if self.back:
            await self._try_back(now)
        r = self.run
        if r is None or not self.active:
            return
        kind, data = r["kind"], self.coordinator.data or {}
        k = KINDS[kind]
        value = _num(data, k["key"])
        if value is None:
            return
        if risks_mold(kind, r["a"], r["b"]) and self.coordinator.mold.at_risk():
            await self._mold()
            return
        if r.get("night") and None not in (night := self._night()) and night != r["night"]:
            await self._end("ended", "changed_night", now)
            return
        before, self.why = self.why, disturbed(self.coordinator, kind, max(r["a"], r["b"]))
        if self.why:
            self._disturbed_at, self._other_since, self._seen = now, None, None
            if r["section"]:  # done again from the next noon on
                r["section"] = None
                r["repeats"] += 1
                r["next"] = next_noon(now).isoformat()
                if r["repeats"] > r["sections"]:
                    await self._end("ended", "disturbed", now)
                    return
            if before != self.why:
                await self._changed()
            return
        if before:
            await self._changed()
        if self._quick(k["key"]):  # e.g. "Cooking" for half an hour: part of the everyday, puts its value back by itself
            self._disturbed_at = now
            self._count(data, now)
            return
        if self._disturbed_at is not None and now - self._disturbed_at < GRACE:
            self._count(data, now)
            return
        if differs(value, float(r["set"])) and not (self._wrote_at is not None and now - self._wrote_at < GRACE):
            self._other_since = self._other_since or now
            if now - self._other_since >= CHANGED_AFTER:
                await self._end("ended", "changed", now, put_back=False)
            return
        self._other_since = None
        self._count(data, now)
        section = r["section"]
        if section and now >= datetime.fromisoformat(section["end"]):
            self._close(section)
            if len(r["points"]) >= r["sections"]:
                await self._end("done", None, now)
                return
            if r["repeats"] > r["sections"]:
                await self._end("ended", "disturbed", now)
                return
            r["section"], r["next"] = None, section["end"]
            await self._changed()
        if not r["section"] and now >= (due := datetime.fromisoformat(r["next"])):
            if now - due > LATE:  # Home Assistant was off, or the unit didn't take the value: from the next noon on
                r["next"] = next_noon(now).isoformat()
                await self._changed()
                return
            await self._open(value, now)
        elif self._saved_at is None or dt_util.utcnow() - self._saved_at >= SAVE_EVERY:
            await self.async_save()

    async def _open(self, value: float, now: datetime) -> None:
        """The next section: the side whose turn it is (a, b, a, b ... by the points there are), its value written."""
        r = self.run
        assert r is not None
        k = KINDS[r["kind"]]
        side = "ab"[len(r["points"]) % 2]
        want = float(r[side])
        if differs(value, want):
            if self._tried_at is not None and now - self._tried_at < RETRY:
                return
            self._tried_at = now
            was, r["set"] = r["set"], want
            await self.async_save()  # marked first: after a crash the value is still known as its own
            try:
                await self.coordinator.async_write(k["key"], want)
            except HomeAssistantError as err:
                _LOGGER.warning("Savings test: %s = %s not set, trying again: %s", k["key"], want, err)
                if self.run is r:
                    r["set"] = was
                return
            self._tried_at = None
            if self.run is not r:  # ended while it was being written: the old value back
                self.back = {"key": k["key"], "kind": r["kind"], "set": want, "to": r["a"]}
                await self._changed()
                return
            self._wrote_at = now
        r["set"] = want
        end = datetime.combine(now.date() + timedelta(days=k["len"]), NOON, now.tzinfo)
        r["section"] = {"side": side, "start": now.isoformat(), "end": end.isoformat(), "h": 0.0, "wh": 0.0, "sum": {}}
        self._seen = now
        await self._changed()

    def _count(self, data: dict, now: datetime) -> None:
        """Adds the time since the last reading to the section (what the unit draws now, like the day's counters)."""
        r = self.run
        last, self._seen = self._seen, now
        if r is None or not (s := r["section"]) or last is None:
            return
        seconds = (now - last).total_seconds()
        interval = self.coordinator.update_interval.total_seconds() if self.coordinator.update_interval else 0
        if not 0 < seconds <= max(MAX_GAP_SECONDS, 3 * interval):
            return
        if now - datetime.fromisoformat(s["start"]) <= timedelta(hours=KINDS[r["kind"]]["settle"]):
            return
        hours = seconds / 3600
        if r["kind"] != "water":
            power = [_num(data, "LeistungKompressor"), _num(data, "LeistungLueftung")]
            if power[0] is None and power[1] is None:
                return
            panels = [n for n in range(ROOM_COUNT) if data.get(f"NBE{n}Heizt")]
            known = [self.coordinator.panel_power[n] for n in panels if self.coordinator.panel_power.get(n)]
            watts = sum(max(0.0, p or 0.0) for p in power) + sum(known)
            extra = {"co2": _num(data, "CurrentCO2") if data.get("HasCO2") and r["kind"] == "ventilation" else None, "room": _num(data, "T7Abluft"),
                     "panel": float(len(panels) - len(known))}  # heating panels whose power isn't entered
        else:
            if _num(data, "LeistungWarmwasserWP") is None:
                return
            watts = (_num(data, "LeistungWarmwasserWP") or 0.0) + (_num(data, "LeistungHeizstab") or 0.0)
            extra = {"shower": _num(data, "WarmwasserDuschminuten")}
        s["h"] += hours
        s["wh"] += watts * hours
        for key, v in {"t": _num(data, "T3Frischluft"), **extra}.items():
            if v is not None:
                acc = s["sum"].setdefault(key, [0.0, 0.0])
                acc[0], acc[1] = acc[0] + v * hours, acc[1] + hours

    def _close(self, s: dict[str, Any]) -> None:
        """A finished section becomes a point - or is done again when too little of it was seen."""
        r = self.run
        assert r is not None
        k = KINDS[r["kind"]]
        if s["h"] < SEEN_SHARE * (k["len"] * 24 - k["settle"]):
            r["repeats"] += 1
            return
        mean = {key: total / hours for key, (total, hours) in s["sum"].items() if hours > 0}
        point = {"side": s["side"], "start": s["start"], "kwh": round(s["wh"] / 1000 / s["h"] * 24, 2),
                 "t": round(mean["t"], 1) if "t" in mean else None}
        for key in ("co2", "room", "shower"):
            if key in mean:
                point[key] = round(mean[key], 1)
        if "panel" in mean:
            point["panel_h"] = round(mean["panel"] * 24, 1)
        r["points"].append(point)

    async def _end(self, state: str, why: str | None, now: datetime, put_back: bool = True) -> None:
        r = self.run
        assert r is not None
        if put_back:
            self._put_back()
        r.update(state=state, why=why, end=now.isoformat(), section=None)
        self.why = self._tried_at = None
        await self._changed()
        await self._try_back(now)

    async def _mold(self) -> None:
        """A room at risk of mould while b ventilates less or cools the rooms at night: over, with the old value. Where the mould watch has raised the
        fans meanwhile, the level goes to the old one now, not to the lower one afterwards."""
        c, r = self.coordinator, self.run
        if c._mold_busy or r is None:  # noqa: SLF001 - it is writing the level right now: at the next reading
            return
        lower = r["kind"] == "ventilation" and differs(float(r["set"]), float(r["a"]))
        if lower and c.mold_raised is not None:
            before, raised = c.mold_raised
            if before == r["set"]:
                c.mold_raised = None
                r["set"] = float(raised)  # what it holds now (at most the old level): put back to the old one below
        await self._end("ended", "mold", dt_util.now())
