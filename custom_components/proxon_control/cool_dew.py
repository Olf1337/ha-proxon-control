"""Cooling and the dew point: while the heat pump cools, the supply air must stay warmer than the dew point of the air in
the rooms, else water condenses on the ducts and the outlets. No Home Assistant imports.

Close: the supply air less than CLOSE above the indoor dew point (from the extract air's temperature and humidity, the
sensor "Indoor dew point"). For SUSTAIN in a row while cooling: at risk. Over again once it is CLEAR above it, or the heat
pump hasn't cooled for a while (GAP). With the protection on, the coordinator pauses the cooling meanwhile (PAUSE at least).
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

CLOSE = 1.0  # K
CLEAR = 2.0  # K
SUSTAIN = timedelta(minutes=30)
GAP = timedelta(minutes=10)
PAUSE = timedelta(minutes=60)


def _num(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


class CoolDew:
    def __init__(self) -> None:
        self.close_since: datetime | None = None
        self.last_cooling: datetime | None = None
        self.risk = False
        self.margin: float | None = None

    def update(self, data: dict, now: datetime) -> dict[str, bool]:
        supply, dew = _num(data.get("T1Zuluft")), _num(data.get("Taupunkt"))
        if supply is None or dew is None:
            return {}
        cooling = bool(data.get("Kuehlbetrieb4Wegeventil")) and bool(_num(data.get("DrehzahlKompressor")))
        self.margin = round(supply - dew, 1)
        if cooling:
            self.last_cooling = now
            if self.margin < CLOSE:
                self.close_since = self.close_since or now
            elif self.margin >= CLEAR:
                self.close_since = None
        elif self.last_cooling is None or now - self.last_cooling > GAP:
            self.close_since = None
        self.risk = self.close_since is not None and now - self.close_since >= SUSTAIN
        return {"KuehlTaupunkt": self.risk}

    def details(self) -> dict[str, Any]:
        return {"margin": self.margin, "close_since": self.close_since.isoformat() if self.close_since else None}
