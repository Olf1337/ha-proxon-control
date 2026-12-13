"""An open window, seen from the room panel's temperature: it falls fast while a window is open in winter. No Home Assistant
imports.

Open: the room is at least DROP cooler than at any time in the last WINDOW (a heating panel or the sun never cools that fast).
Closed again: the temperature rises RECOVER above its lowest point since, or after MAX_OPEN (a window left open for long is no
longer news, and the panel's reading has settled).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

DROP = 1.0  # K
WINDOW = timedelta(minutes=10)
RECOVER = 0.3  # K
MAX_OPEN = timedelta(minutes=45)
ROOMS = 20


@dataclass
class RoomWindow:
    seen: list[tuple[datetime, float]] = field(default_factory=list)
    open_since: datetime | None = None
    low: float | None = None
    drop: float = 0.0


class WindowWatch:
    def __init__(self) -> None:
        self.rooms: dict[int, RoomWindow] = {}

    def update(self, values: dict, now: datetime) -> dict[str, float]:
        out: dict[str, float] = {}
        for n in range(ROOMS):
            temp = values.get(f"NBE{n}Temperatur")
            if not isinstance(temp, (int, float)):
                continue
            temp = float(temp)
            r = self.rooms.setdefault(n, RoomWindow())
            r.seen = [(t, v) for t, v in r.seen if now - t <= WINDOW] + [(now, temp)]
            if r.open_since is None:
                high = max(v for _, v in r.seen)
                if high - temp >= DROP:
                    r.open_since, r.low, r.drop = now, temp, high - temp
            else:
                r.low = min(r.low if r.low is not None else temp, temp)
                r.drop = max(r.drop, max(v for _, v in r.seen) - r.low)
                if temp - r.low >= RECOVER or now - r.open_since >= MAX_OPEN:
                    r.open_since, r.low, r.drop = None, None, 0.0
                    r.seen = [(now, temp)]  # a fresh start: the warm reading from before doesn't open it again
            out[f"NBE{n}FensterOffen"] = 1.0 if r.open_since is not None else 0.0
        return out

    def is_open(self, n: int) -> bool:
        return bool(self.rooms.get(n) and self.rooms[n].open_since is not None)

    def details(self, n: int) -> dict:
        r = self.rooms.get(n)
        if not r or r.open_since is None:
            return {}
        return {"since": r.open_since.isoformat(), "drop": round(r.drop, 1)}
