"""Every heating of the hot-water tank, for the page's review: when, how long, from and to which temperature, how much
electricity (estimated from the rated powers) and the immersion heater's part. No Home Assistant imports.

A charge begins when the heat pump or the immersion heater switches on and ends when both are off; pauses up to JOIN (the
module defrosts, or the heater takes over) belong to it. `cut`: its beginning or end wasn't seen (Home Assistant was off, the
unit not reachable). The last MAX_EVENTS charges are kept (across restarts).
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

MAX_EVENTS = 60
JOIN = timedelta(minutes=10)
MIN_SECONDS = 180  # shorter: the pump only tried, not a charge
MAX_GAP_SECONDS = 15 * 60
# is the heat pump getting slower? The last charges by it alone against the ones before
MIN_RISE = 3.0  # K; less says nothing about the speed
RECENT, BEFORE = 5, 8  # charges needed on each side
SLOWER = 0.8

_NUMBERS = ("pump", "rod", "wh_pump", "wh_rod", "ct")
_TEMPS = ("from", "to", "low_from", "low_to")


def _num(values: dict, key: str) -> float | None:
    v = values.get(key)
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _valid(e: Any) -> bool:
    return (isinstance(e, dict) and isinstance(e.get("start"), str) and isinstance(e.get("end"), str)
            and all(isinstance(e.get(k), (int, float)) for k in _NUMBERS)
            and all(e.get(k) is None or isinstance(e[k], (int, float)) for k in _TEMPS))


class WaterLog:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []  # oldest first; pump/rod: seconds, wh_*: energy, ct: cost
        self.current: dict[str, Any] | None = None
        self.since: str | None = None  # counted since
        self._on = False  # heating at the last reading
        self._watts = (0.0, 0.0)
        self._seen: datetime | None = None

    def update(self, values: dict, now: datetime, max_gap: float = MAX_GAP_SECONDS, price_ct: float | None = None) -> bool:
        """Follow this reading. True when a charge was completed."""
        mid = _num(values, "WarmwasserIstTemperatur")
        if "T300RelaisKompressor" not in values or mid is None:
            return False
        low = _num(values, "WarmwasserUntenTemperatur")
        pump, rod = bool(values.get("T300RelaisKompressor")), bool(values.get("T300RelaisHeizstab"))
        self.since = self.since or now.isoformat()
        gap = None if self._seen is None else (now - self._seen).total_seconds()
        steady = gap is not None and 0 <= gap <= max_gap
        done = False
        if (c := self.current) is not None and not steady:  # nobody saw how it went on
            c["cut"] = True
            done = self._finish()
        if (c := self.current) is not None and gap is not None:
            if self._on:
                hours = gap / 3600
                wh_pump, wh_rod = self._watts[0] * hours, self._watts[1] * hours
                c["pump"] += gap if self._watts[0] or not self._watts[1] else 0
                c["rod"] += gap if self._watts[1] else 0
                c["wh_pump"] += wh_pump
                c["wh_rod"] += wh_rod
                c["ct"] += (wh_pump + wh_rod) / 1000 * (price_ct or 0.0)
                c["end"], c["to"], c["low_to"] = now.isoformat(), mid, low
            if not (pump or rod) and now - datetime.fromisoformat(c["end"]) >= JOIN:
                done = self._finish() or done
        if (pump or rod) and self.current is None:
            self.current = {"start": now.isoformat(), "end": now.isoformat(), "from": mid, "to": mid, "low_from": low, "low_to": low,
                            **dict.fromkeys(_NUMBERS, 0.0), "cut": not steady}
        self._on, self._seen = pump or rod, now
        self._watts = ((_num(values, "LeistungWarmwasserWP") or 0.0) if pump else 0.0,
                       (_num(values, "LeistungHeizstab") or 0.0) if rod else 0.0)
        return done

    def _finish(self) -> bool:
        c, self.current = self.current, None
        if c is None or c["pump"] + c["rod"] < MIN_SECONDS:
            return False
        self.events = [*self.events, _rounded(c)][-MAX_EVENTS:]
        return True

    def running(self) -> dict[str, Any] | None:
        return _rounded(self.current) if self.current is not None else None

    def speed(self) -> dict[str, float] | None:
        """How fast the heat pump alone warms the tank (K an hour, the middle charge of the last ones), and before that."""
        rates = [r for e in self.events if (r := rate(e)) is not None]
        if len(rates) < RECENT + BEFORE:
            return None
        now, before = _median(rates[-RECENT:]), _median(rates[:-RECENT])
        return {"now": round(now, 1), "before": round(before, 1), "slower": now < before * SLOWER}

    def dump(self) -> dict[str, Any]:
        return {"events": self.events, "current": self.current, "since": self.since, "on": self._on, "watts": list(self._watts),
                "seen": self._seen.isoformat() if self._seen else None}

    def load(self, stored: Any) -> None:
        if not isinstance(stored, dict):
            return
        if isinstance(ev := stored.get("events"), list):
            self.events = [e for e in ev if _valid(e)][-MAX_EVENTS:]
        if isinstance(stored.get("since"), str):
            self.since = stored["since"]
        try:
            self._seen = datetime.fromisoformat(stored["seen"])
            pump, rod = stored["watts"]
            self._watts, self._on = (float(pump), float(rod)), bool(stored["on"])
        except (KeyError, TypeError, ValueError):
            self._seen, self._watts, self._on = None, (0.0, 0.0), False
            return
        cur = stored.get("current")
        if isinstance(cur, dict) and _valid(cur):
            self.current = dict(cur)


def rate(e: dict[str, Any]) -> float | None:
    """How fast the tank's average rose (K an hour) in a charge by the heat pump alone; None when it doesn't say much."""
    if e.get("cut") or e["rod"] or not e["pump"] or None in (e["from"], e["to"], e["low_from"], e["low_to"]):
        return None
    rise = (e["to"] + e["low_to"] - e["from"] - e["low_from"]) / 2
    return rise / (e["pump"] / 3600) if rise >= MIN_RISE else None


def _median(values: list[float]) -> float:
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _rounded(c: dict[str, Any]) -> dict[str, Any]:
    return {**c, "pump": round(c["pump"]), "rod": round(c["rod"]), **{k: round(c[k], 1) for k in ("wh_pump", "wh_rod", "ct")}}
