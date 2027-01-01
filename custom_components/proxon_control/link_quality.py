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


class LinkQuality:
    def __init__(self) -> None:
        self.hours: list[dict[str, Any]] = []  # {"t": iso hour (UTC), "n": requests, "r": sent again}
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
        return None if s is None else "many" if s >= MANY else "some" if s >= SOME else "good"

    def dump(self) -> list[dict[str, Any]]:
        return self.hours

    def load(self, stored: Any) -> None:
        if isinstance(stored, list):
            self.hours = [p for p in stored if isinstance(p, dict) and isinstance(p.get("t"), str)
                          and isinstance(p.get("n"), int) and isinstance(p.get("r"), int)]
