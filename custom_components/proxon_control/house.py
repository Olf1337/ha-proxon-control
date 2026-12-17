"""House check: how much heat the house needs per degree of cold, from the unit's own days (no Home Assistant imports).

  * heat loss (W/K): the slope of the day's heat over the outdoor average (days at most HEATING_LIMIT °C) - the heat pump's
    heat (day field kwh_hp) once there are two weeks of it, before that the heat into the supply air,
  * heating limit: the outdoor temperature where the heat pump's line reaches 0,
  * heat a year: the days of the last year when there are enough of them, else the line over a reference year,
  * with the living area a rough class: the heating load at DESIGN_T per m². Room panels, a stove, the sun and people are not
    in it.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from .outlook import HEATING_LIMIT, MIN_DAYS, MIN_SPREAD, _line

# monthly outdoor averages of a German reference year (°C, rounded; DWD test reference year, central Germany)
REF_MONTHS = (0.5, 1.5, 4.5, 9.0, 13.5, 16.5, 18.5, 18.0, 14.0, 9.5, 5.0, 1.5)
REF_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
INSIDE_T = 20.0
DESIGN_T = -12.0  # standard outdoor design temperature in much of Germany
OWN_YEAR_DAYS = 330  # days of the last year needed to count the real year instead of the reference year
# heating load at the design temperature, W per m² of living area -> class (rough, for orientation only)
CLASSES = ((10.0, "passive"), (20.0, "kfw40"), (30.0, "kfw55"), (45.0, "new"), (70.0, "renovated"), (1e9, "old"))


def _cold(days: list[dict], key: str) -> list[tuple[float, float]]:
    return [(float(p["t"]), float(p[key])) for p in days if isinstance(p, dict) and isinstance(p.get("t"), (int, float))
            and p["t"] <= HEATING_LIMIT and isinstance(p.get(key), (int, float))]


def _slope(points: list[tuple[float, float]]) -> tuple[float, float] | None:
    if len(points) < MIN_DAYS or max(t for t, _ in points) - min(t for t, _ in points) < MIN_SPREAD:
        return None
    line = _line(points)
    return line if line and line[1] < 0 else None


def _ref_year(line: tuple[float, float]) -> float:
    a, b = line
    return sum(n * max(0.0, a + b * t) for t, n in zip(REF_MONTHS, REF_DAYS, strict=True))


def check(days: list[dict], area: float | None, today: date) -> dict[str, Any] | None:
    """The house's figures, None while there are too few heating days (or the heat doesn't rise with the cold).

    With two weeks of the heat pump's own heat (kwh_hp) the figures come from it (basis "heat_pump"): what the house needs beyond
    what the heat exchanger brings back - only then is there a heating limit and a class. Before that the heat into the supply air
    (basis "supply_air", the heat recovery in it: it falls to 0 only near room temperature, so no heating limit)."""
    net = _slope(_cold(days, "kwh_hp"))
    gross = net or _slope(_cold(days, "kwh"))
    if gross is None:
        return None
    key = "kwh_hp" if net else "kwh"
    a, b = gross
    since = (today - timedelta(days=365)).isoformat()
    year_days = [p for p in days if isinstance(p, dict) and str(p.get("d", "")) >= since and isinstance(p.get(key), (int, float))]
    own = len(year_days) >= OWN_YEAR_DAYS
    limit = -a / b
    h = -b * 1000 / 24
    out: dict[str, Any] = {
        "heat_loss": round(h), "basis": "heat_pump" if net else "supply_air",
        "limit": round(limit, 1) if net and 5 <= limit <= 25 else None,
        "year_kwh": round(sum(float(p[key]) for p in year_days) if own else _ref_year(gross)), "year_estimated": not own,
        "days": len(_cold(days, key)), "area": area or None, "load": None, "load_m2": None, "year_kwh_m2": None, "class": None,
    }
    if net is not None and area:
        load = h * (INSIDE_T - DESIGN_T)
        out["load"], out["load_m2"] = round(load), round(load / area, 1)
        out["year_kwh_m2"] = round(out["year_kwh"] / area, 1)
        out["class"] = next(name for top, name in CLASSES if load / area <= top)
    return out
