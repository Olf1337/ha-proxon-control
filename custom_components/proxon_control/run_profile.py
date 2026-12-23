"""How the heat pump runs by outdoor temperature: how much of the time, and how long each time it starts. No Home Assistant
imports.

Counted per day and per STEP degrees of fresh air temperature (seconds watched, seconds running, starts), while the unit may
heat; hours with cooling, in summer mode or switched off aren't counted. The last MAX_DAYS days are kept (across restarts).
"""
from __future__ import annotations

from datetime import datetime
import math
from typing import Any

from .registers import MODE_OFF, MODE_SUMMER

STEP = 2
MAX_DAYS = 365
MAX_GAP_SECONDS = 15 * 60
COOLING = 2  # AktuellerBetrieb
MIN_WATCHED_H = 6.0  # a class with less says nothing
THROUGH = 0.9  # runs at least this share of the time ...
THROUGH_STARTS = 3.0  # ... and starts at most this often in 24 h: runs through
SHORT_MIN = 30.0  # minutes per start on average: short runs
MIN_STARTS = 5


class RunProfile:
    def __init__(self) -> None:
        self.days: list[dict[str, Any]] = []  # {"d": day, "c": {"-4": [watched s, running s, starts]}}, oldest first
        self._on: bool | None = None
        self._seen: datetime | None = None

    def update(self, values: dict, now: datetime, max_gap: float = MAX_GAP_SECONDS) -> None:
        """Count the time since the last reading (now: local time) at this reading's outdoor temperature."""
        rpm, out, mode = values.get("DrehzahlKompressor"), values.get("T3Frischluft"), values.get("Betriebsart")
        if (not isinstance(rpm, (int, float)) or not isinstance(out, (int, float)) or mode in (MODE_OFF, MODE_SUMMER)
                or values.get("AktuellerBetrieb") == COOLING):
            self._on = self._seen = None
            return
        on = rpm > 0
        if self._seen is not None and 0 < (gap := (now - self._seen).total_seconds()) <= max_gap:
            c = self._class(now, out)
            c[0] += gap
            c[1] += gap if self._on else 0.0
            if on and self._on is False:
                c[2] += 1
        self._on, self._seen = on, now

    def _class(self, now: datetime, out: float) -> list[float]:
        day = now.date().isoformat()
        if not self.days or self.days[-1]["d"] != day:
            self.days = [*self.days, {"d": day, "c": {}}][-MAX_DAYS:]
        return self.days[-1]["c"].setdefault(str(math.floor(out / STEP) * STEP), [0.0, 0.0, 0])

    def classes(self) -> list[dict[str, Any]]:
        """All days together, the coldest first: from which temperature (t, STEP wide), hours watched, share of the time running
        (%), starts, starts in 24 h, and minutes per start (None while there was none)."""
        total: dict[int, list[float]] = {}
        for day in self.days:
            for t, (watched, running, starts) in day["c"].items():
                acc = total.setdefault(int(t), [0.0, 0.0, 0.0])
                acc[0], acc[1], acc[2] = acc[0] + watched, acc[1] + running, acc[2] + starts
        return [{"t": t, "h": round(w / 3600, 1), "share": round(100 * r / w, 1), "starts": int(n), "per_day": round(n / (w / 86400), 1),
                 "run_min": round(r / 60 / n) if n else None}
                for t, (w, r, n) in sorted(total.items()) if w >= MIN_WATCHED_H * 3600]

    def summary(self) -> dict[str, int | None]:
        """Below which outdoor temperature it runs through, and from which its runs are short (None: not seen)."""
        classes = self.classes()
        through = None
        for c in classes:  # from the coldest on
            if c["share"] < 100 * THROUGH or c["per_day"] > THROUGH_STARTS:
                break
            through = c["t"] + STEP
        short = None
        for c in reversed(classes):  # from the warmest on; classes with hardly a start don't say
            if c["starts"] < MIN_STARTS:
                continue
            if c["run_min"] >= SHORT_MIN:
                break
            short = c["t"]
        return {"through_below": through, "short_from": short}

    def run_hours(self, last: int = 7) -> float | None:
        """Average length of a run over the last days (h); None while it didn't run."""
        cells = [v for day in self.days[-last:] for v in day["c"].values()]
        running, starts = sum(c[1] for c in cells), sum(c[2] for c in cells)
        return round(running / 3600 / max(1, starts), 2) if running else None

    def dump(self) -> dict[str, Any]:
        return {"days": self.days, "on": self._on, "seen": self._seen.isoformat() if self._seen else None}

    def load(self, stored: Any) -> None:
        if not isinstance(stored, dict):
            return
        days = stored.get("days")
        self.days = [d for d in days if _valid(d)][-MAX_DAYS:] if isinstance(days, list) else []
        try:
            self._seen, self._on = datetime.fromisoformat(stored["seen"]), stored["on"]
        except (KeyError, TypeError, ValueError):
            self._seen = self._on = None


def _valid(d: Any) -> bool:
    if not isinstance(d, dict) or not isinstance(d.get("d"), str) or not isinstance(d.get("c"), dict):
        return False
    return all(t.lstrip("-").isdigit() and isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v)
               for t, v in d["c"].items())
