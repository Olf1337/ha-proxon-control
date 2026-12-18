"""Who changed what at the unit, and when: Home Assistant (anything the integration wrote) or somebody else (the room panels,
the unit's control panel, the Proxon app). No Home Assistant imports.

Each reading is compared with the one before; a setting that differs is a change. It counts as Home Assistant's when the
integration wrote one of its values within OURS (the hot-water module takes up to a minute and a half to take a value
over), else as made elsewhere. The first reading only sets the start. A changed weekly ventilation schedule is one change
("schedule"), whatever and how much changed in it. The boost ventilation ending by itself (its timer) isn't one.
The last MAX_EVENTS changes are kept (across restarts), the oldest go first.
"""
from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
from typing import Any

from .registers import MODE_KEYS, ROOM_COUNT, SCHEDULE_KEYS, room_target

MAX_EVENTS = 100
OURS = timedelta(minutes=5)
SAME = 0.05  # values closer than this are the same (tenths of a degree come as floats)

# setting -> the unit's value it is read from (also the one written)
SETTINGS = (
    "Betriebsart", "Luefterstufe", "Intensivlueftung", "SollWassertemperatur", "T300Betriebsart", "E-Heizstab",
    "Soll-E-Heizstab-Temperatur", "GlobalKuehlungFreigabe", "Legionellenfunktion", "NachtabsenkungAktiv",
    "NachtabsenkungTemperatur", "ZeitprogrammAktiv", "BypassMinFrischluft", "GrenzwertCO2", "GrenzwertFeuchte",
    "T300DisplayStandby",
)


def _items(values: dict, rooms: Iterable[int]) -> dict[str, tuple[Any, tuple[str, ...]]]:
    """item -> (its value now, the unit's values that change it)."""
    out: dict[str, tuple[Any, tuple[str, ...]]] = {}
    for key in SETTINGS:
        v = values.get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out[key] = (MODE_KEYS.get(int(v), int(v)) if key == "Betriebsart" else float(v), (key,))
    for n in rooms:
        t = room_target(values, n)
        if isinstance(t, (int, float)):
            out[f"room{n}"] = (float(t), (f"NBE{n}MittelTemperatur", f"NBE{n}OffsetTemperatur"))
    sched = tuple(values.get(k) for k in sorted(SCHEDULE_KEYS))
    if any(v is not None for v in sched):
        out["schedule"] = (sched, tuple(SCHEDULE_KEYS))
    return out


def _differs(a: Any, b: Any) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) >= SAME
    return a != b


class ChangeLog:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []  # oldest first: t (ISO), item, from, to, src ("ha" / "other")
        self.since: str | None = None
        self._last: dict[str, Any] | None = None
        self._ours: dict[str, datetime] = {}  # the unit's value -> when the integration last wrote it

    def wrote(self, keys: Iterable[str], now: datetime) -> None:
        """The integration wrote these values of the unit (and read them back)."""
        for k in keys:
            self._ours[k] = now

    def update(self, values: dict, now: datetime, rooms: Iterable[int] = range(ROOM_COUNT)) -> bool:
        """Compares this reading with the one before; True when a change was written down."""
        items = _items(values, rooms)
        if self.since is None:
            self.since = now.isoformat()
        last, self._last = self._last, {k: v for k, (v, _) in items.items()}
        self._ours = {k: t for k, t in self._ours.items() if now - t <= OURS}
        if last is None:
            return False
        added = False
        for item, (value, keys) in items.items():
            if item not in last or not _differs(last[item], value):
                continue
            ours = any(k in self._ours for k in keys)
            if item == "Intensivlueftung" and not value and not ours:
                continue  # its timer ran out
            self.events.append({"t": now.isoformat(), "item": item, "from": None if item == "schedule" else last[item],
                                "to": None if item == "schedule" else value, "src": "ha" if ours else "other"})
            added = True
        del self.events[:-MAX_EVENTS]
        return added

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
                {"t": e["t"], "item": e["item"], "from": e.get("from"), "to": e.get("to"), "src": e.get("src") or "other"}
                for e in events
                if isinstance(e, dict) and isinstance(e.get("t"), str) and isinstance(e.get("item"), str)
            ][-MAX_EVENTS:]
