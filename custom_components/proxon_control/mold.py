"""Mould risk per room: the humidity at the coldest spot of the room's outside walls (a corner, a window reveal). No Home
Assistant imports.

The air's water content is about the same in every room (the unit mixes it): it comes from the extract air's humidity and
temperature. The coldest spot of a wall is assumed as DIN 4108-2 does for thermal bridges: its temperature factor f_Rsi = 0.7,
i.e. 70 % of the way from outside to inside. Mould can grow where the humidity there stays at 80 % or more for days; a
room counts as at risk after SUSTAIN at RISK % or more, and no longer once it is below CLEAR %.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
import math

from .registers import ROOM_COUNT

F_RSI = 0.7
RISK = 80.0  # % at the coldest spot
CLEAR = 75.0
SUSTAIN = timedelta(hours=6)


def saturation(t: float) -> float:
    """Saturation vapour pressure over water (hPa), Magnus formula."""
    return 6.112 * math.exp(17.62 * t / (243.12 + t))


def dew_point(t: float, rh: float) -> float:
    """Dew point (°C) of air at t °C and rh %."""
    g = math.log(max(rh, 0.1) / 100) + 17.62 * t / (243.12 + t)
    return 243.12 * g / (17.62 - g)


def spot(room: float, outside: float) -> float:
    """The temperature of the coldest spot of the room's outside walls."""
    return outside + F_RSI * (room - outside)


@dataclass
class MoldRoom:
    since: datetime | None = None  # at RISK % or more since
    flagged: bool = False
    spot_rh: float | None = None
    spot_t: float | None = None


class MoldWatch:
    def __init__(self) -> None:
        self.rooms: dict[int, MoldRoom] = {}

    def update(self, values: dict, now: datetime) -> dict[str, float]:
        out: dict[str, float] = {}
        raw = [values.get(k) for k in ("LuftfeuchteRel", "T7Abluft", "T3Frischluft")]
        if not all(isinstance(v, (int, float)) for v in raw):
            return out
        rh, extract, outside = (float(v) for v in raw)  # type: ignore[arg-type]
        if not 0 < rh <= 100:
            return out
        vapour = rh / 100 * saturation(extract)
        out["Taupunkt"] = round(dew_point(extract, rh), 1)
        for n in range(ROOM_COUNT):
            temp = values.get(f"NBE{n}Temperatur")
            if not isinstance(temp, (int, float)):
                continue
            r = self.rooms.setdefault(n, MoldRoom())
            r.spot_t = spot(float(temp), outside)
            r.spot_rh = min(100.0, 100 * vapour / saturation(r.spot_t))
            if r.spot_rh >= RISK:
                r.since = r.since or now
                r.flagged = r.flagged or now - r.since >= SUSTAIN
            elif r.spot_rh < CLEAR:
                r.since, r.flagged = None, False
            else:
                r.since = None  # between the two: a flag stays, the count starts over
            out[f"NBE{n}Schimmelgefahr"] = 1.0 if r.flagged else 0.0
        return out

    def at_risk(self) -> list[int]:
        return sorted(n for n, r in self.rooms.items() if r.flagged)

    def details(self, n: int) -> dict:
        r = self.rooms.get(n)
        if not r or r.spot_rh is None or r.spot_t is None:
            return {}
        return {"coldest_spot_humidity": round(r.spot_rh), "coldest_spot_temperature": round(r.spot_t, 1),
                "at_risk_since": r.since.isoformat() if r.since else None}
