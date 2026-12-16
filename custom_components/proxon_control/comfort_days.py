"""Comfort per room and day, for the comfort card of the year and month in review (no Home Assistant imports).

For every room with a thermostat: its average temperature, the hours it was more than BELOW under its target, the hours
more than ABOVE over it, and the hours a window was open (as windows.py saw it). One point per finished day, kept for
MAX_DAYS; "in comfort" is the rest of the day.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from .registers import room_target

BELOW = 0.5  # K under the target: too cold
ABOVE = 1.0  # K over the target: too warm
MAX_DAYS = 400
MIN_READINGS = 10  # a room's day counts from this many readings on


class ComfortDays:
    def __init__(self) -> None:
        self.day = ""
        self.seen: str | None = None
        self.acc: dict[str, list[float]] = {}  # room -> [temperature sum, readings, s below, s above, s window open, s counted]
        self.days: list[dict] = []

    def load(self, data: Any) -> None:
        if isinstance(data, dict):
            self.day, self.seen = str(data.get("day") or ""), data.get("seen")
            self.acc = {k: list(v) for k, v in (data.get("acc") or {}).items() if isinstance(v, list) and len(v) == 6}
            self.days = [p for p in data.get("days") or [] if isinstance(p, dict) and "d" in p][-MAX_DAYS:]

    def dump(self) -> dict:
        return {"day": self.day, "seen": self.seen, "acc": self.acc, "days": self.days}

    def point(self) -> dict | None:
        """The day so far: room -> [average °C, h below, h above, h window open, h counted]."""
        rooms = {k: [round(a[0] / a[1], 1), round(a[2] / 3600, 1), round(a[3] / 3600, 1), round(a[4] / 3600, 1), round(a[5] / 3600, 1)]
                 for k, a in self.acc.items() if a[1] >= MIN_READINGS}
        return {"d": self.day, "r": rooms} if rooms else None

    def update(self, values: dict, rooms: list[int], open_rooms: set[int], now: datetime, max_gap: float) -> None:
        day = now.date().isoformat()
        last = datetime.fromisoformat(self.seen) if self.seen else None
        if self.day != day:
            if self.day and (p := self.point()):
                self.days = [*(q for q in self.days if q.get("d") != p["d"]), p][-MAX_DAYS:]
            self.day, self.acc, last = day, {}, None
        step = (now - last).total_seconds() if last is not None else 0.0
        if not 0 < step <= max_gap:
            step = 0.0
        for n in rooms:
            temp, target = values.get(f"NBE{n}Temperatur"), room_target(values, n)
            if not isinstance(temp, (int, float)) or not isinstance(target, (int, float)):
                continue
            a = self.acc.setdefault(str(n), [0.0, 0, 0.0, 0.0, 0.0, 0.0])
            a[0] += float(temp)
            a[1] += 1
            a[5] += step
            if temp < target - BELOW:
                a[2] += step
            elif temp > target + ABOVE:
                a[3] += step
            if n in open_rooms:
                a[4] += step
        self.seen = now.isoformat()

    def yesterday_share(self) -> float | None:
        """The share of yesterday's counted time all rooms were in comfort (%)."""
        if not self.days:
            return None
        r = self.days[-1].get("r") or {}
        total = sum(v[4] for v in r.values())
        bad = sum(v[1] + v[2] for v in r.values())
        return round(100 * (1 - bad / total)) if total > 0 else None
