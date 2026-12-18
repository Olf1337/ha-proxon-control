"""Bypass watch: whether the bypass flap does what the air says it should. No Home Assistant imports.

Closed although it should open: the house is warm (extract air WARM or more), the fresh air at least COOLER below it and
at least MARGIN above the lowest fresh air the bypass is set to open at, in summer or comfort mode, without the heat pump
cooling - for NEED in all over the last LOOK, and never open meanwhile under these conditions.
Open although it shouldn't: the fresh air COLD_OPEN or more below that lowest fresh air, for NEED_OPEN in all over LOOK.
Either one means a flap that sticks (or a setting that doesn't fit). Nothing is known after a restart: it watches again.
"""
from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta
from typing import Any

from .registers import MODE_COMFORT, MODE_SUMMER

WARM = 24.0  # °C extract air
COOLER = 3.0  # K the fresh air below the extract air
MARGIN = 1.0  # K above the bypass's lowest fresh air
COLD_OPEN = 2.0  # K below it
NEED = timedelta(hours=6)
NEED_OPEN = timedelta(hours=1)
LOOK = timedelta(hours=72)
MAX_STEP = timedelta(minutes=15)  # a longer gap between readings counts only this much


def _num(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


class BypassWatch:
    def __init__(self) -> None:
        # (time, seconds, what): "closed" should open but is closed, "fine" should open and is open, "cold" open in the cold
        self._seen: deque[tuple[datetime, float, str]] = deque()
        self._last: datetime | None = None
        self.stuck: str | None = None  # "closed" / "open" / None

    def update(self, data: dict, now: datetime) -> dict[str, bool]:
        step = min(now - self._last, MAX_STEP).total_seconds() if self._last is not None and now > self._last else 0.0
        self._last = now
        fresh, extract, lowest = _num(data.get("T3Frischluft")), _num(data.get("T7Abluft")), _num(data.get("BypassMinFrischluft"))
        flap = data.get("Bypass")
        if fresh is None or extract is None or lowest is None or flap is None:
            return {}
        is_open = bool(flap)
        mode = int(data.get("Betriebsart", 0) or 0)
        cooling = bool(data.get("Kuehlbetrieb4Wegeventil")) and bool(data.get("DrehzahlKompressor"))
        should = (mode in (MODE_SUMMER, MODE_COMFORT) and not cooling and extract >= WARM
                  and fresh <= extract - COOLER and fresh >= lowest + MARGIN)
        what = "fine" if should and is_open else "closed" if should else "cold" if is_open and fresh <= lowest - COLD_OPEN else None
        if what and step:
            self._seen.append((now, step, what))
        while self._seen and now - self._seen[0][0] > LOOK:
            self._seen.popleft()
        total = {k: sum(s for _, s, w in self._seen if w == k) for k in ("closed", "fine", "cold")}
        if total["cold"] >= NEED_OPEN.total_seconds():
            self.stuck = "open"
        elif total["closed"] >= NEED.total_seconds() and not total["fine"]:
            self.stuck = "closed"
        else:
            self.stuck = None
        return {"BypassKlemmt": self.stuck is not None}

    def details(self) -> dict[str, Any]:
        hours = {k: round(sum(s for _, s, w in self._seen if w == k) / 3600, 1) for k in ("closed", "fine", "cold")}
        return {"reason": self.stuck, "hours_should_open_closed": hours["closed"], "hours_should_open_open": hours["fine"],
                "hours_open_in_cold": hours["cold"]}
