"""After a break: whether the unit's settings are still as before. No Home Assistant imports.

With every reading the settings are noted (like a snapshot of settings_backup.py). A reading GAP or more after the last one
- the unit was unreachable (power cut, network) or Home Assistant was off - is compared with the settings noted before the
break. What differs is reported (binary sensor, notice on the page) and the settings from before are kept as a snapshot
("outage"), to be put back with restore_settings. The report ends when nothing differs any more (put back or set again)
or when it is confirmed (action keep_settings).
"""
from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
from typing import Any

from .settings_backup import diff, take

GAP = timedelta(minutes=5)  # shorter breaks (a restart of Home Assistant) are not checked


class OutageCheck:
    def __init__(self) -> None:
        self.last: dict[str, Any] | None = None  # the settings of the last complete reading
        self.last_t: datetime | None = None  # when the unit last answered
        # {"off", "on", "snapshot", "items"}: a break after which these settings differed
        self.found: dict[str, Any] | None = None

    def update(self, values: dict, rooms: Iterable[int], now: datetime, interval: float = 0) -> dict[str, Any] | None:
        """Called with every reading; returns the snapshot from before the break when this reading shows changed settings."""
        rooms = list(rooms)
        new: dict[str, Any] | None = None
        gap = max(GAP, timedelta(seconds=3 * interval))
        if self.last is not None and self.last_t is not None and now - self.last_t >= gap and (changed := diff(self.last, values)):
            new = {**self.last, "kind": "outage"}
            self.found = {"off": self.last_t.isoformat(), "on": now.isoformat(), "snapshot": new["t"],
                          "items": [d["item"] for d in changed]}
        snap = take(values, rooms, now, "last")
        if snap is not None:
            self.last = snap
        self.last_t = now
        return new

    def changes(self, snapshot: dict[str, Any] | None, values: dict) -> list[dict[str, Any]]:
        """What of the settings changed by the break still differs (later changes don't count); the report ends once none does."""
        if self.found is None:
            return []
        if snapshot is None:  # no longer kept: nothing to put back
            self.found = None
            return []
        items = self.found.get("items")
        left = [d for d in diff(snapshot, values) if not isinstance(items, list) or d["item"] in items]
        if not left:
            self.found = None
        return left

    def confirm(self) -> None:
        self.found = None

    def dump(self) -> dict[str, Any]:
        return {"last": self.last, "last_t": self.last_t.isoformat() if self.last_t else None, "found": self.found}

    def load(self, stored: Any) -> None:
        if not isinstance(stored, dict):
            return
        if isinstance(stored.get("last"), dict):
            self.last = stored["last"]
        if isinstance(stored.get("last_t"), str):
            try:
                self.last_t = datetime.fromisoformat(stored["last_t"])
            except ValueError:
                self.last_t = None
        found = stored.get("found")
        if isinstance(found, dict) and all(isinstance(found.get(k), str) for k in ("off", "on", "snapshot")):
            self.found = found
