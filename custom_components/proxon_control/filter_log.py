"""Every filter change, for the page's review: when, and after how many running hours. No Home Assistant imports.

The unit doesn't report a change; its filter running hours start again from 0 when the change is confirmed at its panel,
so a drop of them by more than RESET_HOURS is one (as the sensor "Filters changed" sees it). The hours before the drop are
how long that filter ran. The last MAX_EVENTS changes are kept (across restarts).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

RESET_HOURS = 24
MAX_EVENTS = 20


class FilterLog:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []  # oldest first: t (ISO), hours (the filter's running hours when changed)
        self._prev: float | None = None

    def update(self, hours: Any, now: datetime) -> bool:
        """True when a change was seen in this reading."""
        if not isinstance(hours, (int, float)) or isinstance(hours, bool):
            return False
        hours = float(hours)
        prev, self._prev = self._prev, hours
        if prev is None or hours >= prev - RESET_HOURS:
            return False
        self.events = [*self.events, {"t": now.isoformat(), "hours": round(prev, 1)}][-MAX_EVENTS:]
        return True

    def dump(self) -> dict[str, Any]:
        return {"events": self.events, "prev": self._prev}

    def load(self, stored: Any) -> None:
        if not isinstance(stored, dict):
            return
        if isinstance(stored.get("prev"), (int, float)):
            self._prev = float(stored["prev"])
        ev = stored.get("events")
        if isinstance(ev, list):
            self.events = [{"t": e["t"], "hours": float(e["hours"])} for e in ev
                           if isinstance(e, dict) and isinstance(e.get("t"), str) and isinstance(e.get("hours"), (int, float))][-MAX_EVENTS:]
