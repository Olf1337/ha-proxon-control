"""How well the home network carries the requests to the unit. No Home Assistant imports.

UDP packets get lost without anybody noticing; the integration then sends the request again (local.py). This counts, per hour
over the last day, how many requests there were and how many had to be sent again: a bad cable or switch, or another program
talking to the unit, shows before readings fail. A unit that is switched off doesn't count: nothing was connected then.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

LOOK = timedelta(hours=24)
NEED = 100  # requests before the share says anything
SOME = 1.0  # % sent again: more than now and then
MANY = 5.0  # %: a reading may fail
MANY_DROPS = 10  # readings without any answer in 24 hours
SHORT = timedelta(minutes=15)  # silent for longer: switched off or no network, which says nothing about lost packets
MAX_DROPS = 300


class Drops:
    """When the unit didn't answer a reading in the home network, although it was asked again: from when to when, how many
    readings failed meanwhile and why. Written by the connection (api.py), for the diagnostics and the level below."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []  # {"from": iso (UTC), "to": iso or None while it lasts, "n": readings, "why": text}

    def failed(self, now: datetime, why: str) -> None:
        if self.events and self.events[-1]["to"] is None:
            self.events[-1] = {**self.events[-1], "n": self.events[-1]["n"] + 1, "why": why}
        else:
            self.events = [*self.events, {"from": now.isoformat(timespec="seconds"), "to": None, "n": 1, "why": why}][-MAX_DROPS:]

    def works(self, now: datetime) -> None:
        if self.events and self.events[-1]["to"] is None:
            self.events[-1] = {**self.events[-1], "to": now.isoformat(timespec="seconds")}

    def short(self, now: datetime) -> int:
        """Short silences in the last 24 hours."""
        return sum(1 for e in self.events if e["to"] and now - datetime.fromisoformat(e["from"]) < LOOK
                   and datetime.fromisoformat(e["to"]) - datetime.fromisoformat(e["from"]) <= SHORT)

    def dump(self) -> list[dict[str, Any]]:
        return list(self.events)

    def load(self, stored: Any) -> None:
        def ok(e: Any) -> bool:
            try:
                return (datetime.fromisoformat(e["from"]).tzinfo is not None and isinstance(e["n"], int) and isinstance(e["why"], str)
                        and (e["to"] is None or datetime.fromisoformat(e["to"]).tzinfo is not None))
            except (KeyError, TypeError, ValueError):
                return False

        if isinstance(stored, list):
            self.events = [e for e in stored if ok(e)][-MAX_DROPS:]


class LinkQuality:
    def __init__(self) -> None:
        self.hours: list[dict[str, Any]] = []  # {"t": iso hour (UTC), "n": requests, "r": sent again}
        self.drops = Drops()  # the connection's own, in the home network (coordinator.py)
        self.failed = 0  # short silences in the last 24 hours, at the last update
        self._last = (0, 0)  # the connection's counters at the last update (they start at 0 with the integration)

    def update(self, asked: int, resent: int, now: datetime, count: bool = True) -> None:
        """asked, resent: the connection's counters since the start. now: UTC. count: False while nothing is sent
        again (switched off): those requests would only make the share look better than the connection is."""
        n, r = asked - self._last[0], resent - self._last[1]
        if n < 0 or r < 0:  # a new connection counts from 0
            n, r = asked, resent
        self._last = (asked, resent)
        hour = now.replace(minute=0, second=0, microsecond=0)
        if count and (n or r):
            if not self.hours or self.hours[-1]["t"] != hour.isoformat():
                self.hours.append({"t": hour.isoformat(), "n": 0, "r": 0})
            self.hours[-1]["n"] += n
            self.hours[-1]["r"] += r
        self.failed = self.drops.short(now)
        cut = (hour - LOOK).isoformat()
        self.hours = [p for p in self.hours if p["t"] > cut]

    @property
    def requests(self) -> int:
        return sum(p["n"] for p in self.hours)

    @property
    def resent(self) -> int:
        return sum(p["r"] for p in self.hours)

    @property
    def share(self) -> float | None:
        """Requests sent again in the last 24 hours, in %."""
        n = self.requests
        return round(min(100.0, 100 * self.resent / n), 2) if n >= NEED else None

    @property
    def level(self) -> str | None:
        s = self.share
        if s is None:
            return None
        return "many" if s >= MANY or self.failed >= MANY_DROPS else "some" if s >= SOME or self.failed else "good"

    def dump(self) -> list[dict[str, Any]]:
        return self.hours

    def load(self, stored: Any) -> None:
        if isinstance(stored, list):
            self.hours = [p for p in stored if isinstance(p, dict) and isinstance(p.get("t"), str)
                          and isinstance(p.get("n"), int) and isinstance(p.get("r"), int)]
