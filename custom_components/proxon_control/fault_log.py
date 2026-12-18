"""The unit's faults over time, for the page's review: when a fault came, when it went, what it was. No Home Assistant imports.

A fault counts from the first reading that reports it. It ends at the last reading that reported it, once the unit has
reported nothing for a while (the coordinator's FAULT_HOLD: a standing fault shows only now and then in the fault words).
While a fault stands, more words or hot-water module faults that show up belong to the same one. The last MAX_EVENTS
faults are kept (across restarts), the oldest go first.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

MAX_EVENTS = 30


class FaultLog:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []  # oldest first: start, last (ISO times), end (None while open), words, t300
        self.since: str | None = None  # since when faults are written down (ISO time)

    def update(self, now: datetime, held: dict[str, int], seen: dict[str, int], t300: list[str]) -> None:
        """`held`: the faults that count now (the coordinator holds a fault for a while after the last reading of it);
        `seen`: the ones this reading reports; `t300`: the hot-water module's fault names in this reading."""
        if self.since is None:
            self.since = now.isoformat()
        open_ = self.events[-1] if self.events and self.events[-1]["end"] is None else None
        if not held:
            if open_ is not None:
                open_["end"] = open_["last"]
            return
        if open_ is None:
            open_ = {"start": now.isoformat(), "last": now.isoformat(), "end": None, "words": {}, "t300": []}
            self.events.append(open_)
            del self.events[:-MAX_EVENTS]
        if seen:
            open_["last"] = now.isoformat()
        for key, word in {**held, **seen}.items():
            open_["words"][key] = int(open_["words"].get(key, 0)) | int(word)
        for name in t300:
            if name not in open_["t300"]:
                open_["t300"].append(name)

    def dump(self) -> dict[str, Any]:
        return {"since": self.since, "events": self.events}

    def load(self, stored: Any) -> None:
        if not isinstance(stored, dict):
            return
        if isinstance(stored.get("since"), str):
            self.since = stored["since"]
        events = stored.get("events")
        if isinstance(events, list):
            self.events = [
                {"start": e["start"], "last": e.get("last") or e["start"], "end": e.get("end"),
                 "words": {str(k): int(v) for k, v in (e.get("words") or {}).items() if isinstance(v, int)},
                 "t300": [str(n) for n in e.get("t300") or []]}
                for e in events if isinstance(e, dict) and isinstance(e.get("start"), str)
            ][-MAX_EVENTS:]
