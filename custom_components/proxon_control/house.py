"""House check: how much heat the house needs per degree of cold, from the unit's own days (no Home Assistant imports).

  * a straight line through the heat pump's heat a day (day field kwh_hp) over the outdoor average, days at most HEATING_LIMIT °C:
    the heat a day at 0 °C, how much more per degree (as W/K: the heat loss), and the heating limit where the line reaches 0.
    Not the whole heat into the supply air: most of that only comes back from the extract air, the house doesn't need it,
    With the room heating panels' heat (day field el_h x their entered power) once enough days know it,
  * heat a year: the days of the last year when there are enough of them, else - from YEAR_MIN_DAYS heating days and with a
    plausible heating limit - the line over a reference year,
  * with the living area a rough class: the heating load at DESIGN_T per m². A stove, the sun and people are not in it.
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
YEAR_MIN_DAYS = 30  # heating days before the line is carried on to a whole year
OWN_YEAR_DAYS = 330  # days of the last year needed to count the real year instead of the reference year
PANEL_MIN_H = 0.1  # a room panel that ran less on a day doesn't matter
# Heating load at the design temperature, W per m² of living area -> class. An estimate: KfW itself compares primary energy and
# the envelope's transmission loss with a reference building, neither of which the unit can measure. Published guide values differ
# (KfW 55: 15-30 or 30-50 W/m², KfW 70: 40-60, partly renovated: 50-80, passive house: up to 10); these lie between them.
CLASSES = ((10.0, "passive"), (20.0, "kfw40"), (35.0, "kfw55"), (50.0, "kfw70"), (80.0, "renovated"), (1e9, "old"))
CLASS_MARGIN = 1.1  # within 10 % of a boundary both classes are named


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


def _panel_kwh(p: dict, power: dict[int, float]) -> float | None:
    """The room heating panels' heat of a day: hours x entered power. None: not recorded yet, or a panel ran without a power."""
    hours = p.get("el_h")
    if not isinstance(hours, dict):
        return None
    if any(h >= PANEL_MIN_H and not power.get(int(n)) for n, h in hours.items()):
        return None
    return sum(h * power.get(int(n), 0.0) / 1000 for n, h in hours.items())


def _with_panels(days: list[dict], power: dict[int, float]) -> list[dict]:
    """The days with the heat of heat pump and room panels together, only those where both are known."""
    return [{**p, "heat": p["kwh_hp"] + el} for p in days if isinstance(p, dict) and isinstance(p.get("kwh_hp"), (int, float))
            and (el := _panel_kwh(p, power)) is not None]


def _class(load_m2: float) -> tuple[str, str]:
    """The class and, close to a boundary, its neighbour: (better, worse), the same twice when it is clear."""
    names = [name for _, name in CLASSES]
    i = next(i for i, (top, _) in enumerate(CLASSES) if load_m2 <= top)
    if i and load_m2 <= CLASSES[i - 1][0] * CLASS_MARGIN:
        return names[i - 1], names[i]
    if i < len(CLASSES) - 1 and load_m2 * CLASS_MARGIN >= CLASSES[i][0]:
        return names[i], names[i + 1]
    return names[i], names[i]


def heating_days(days: list[dict]) -> int:
    """The days the check can use so far."""
    return len(_cold(days, "kwh_hp"))


def check(days: list[dict], area: float | None, today: date, power: dict[int, float] | None = None) -> dict[str, Any] | None:
    """The house's figures, None while there are too few heating days (or the heat doesn't rise with the cold).
    power: the room heating panels' entered power (W) by room."""
    power = power or {}
    recent = [p for p in days if isinstance(p, dict) and isinstance(p.get("t"), (int, float)) and p["t"] <= HEATING_LIMIT][-YEAR_MIN_DAYS:]
    unknown = any(isinstance(p.get("el_h"), dict) and _panel_kwh(p, power) is None for p in recent)  # a panel without a power
    key, both = "kwh_hp", _with_panels(days, power)
    line = _slope(_cold(days, key))
    n, n_both = heating_days(days), len(_cold(both, "heat"))
    # with the room panels as soon as their days carry a line, and not by giving up the year the longer record allows
    if not unknown and (n_both >= YEAR_MIN_DAYS or n < YEAR_MIN_DAYS) and (whole := _slope(_cold(both, "heat"))):
        key, days, line, n = "heat", both, whole, n_both
    if line is None:
        return None
    a, b = line
    since = (today - timedelta(days=365)).isoformat()
    year_days = [p for p in days if isinstance(p, dict) and str(p.get("d", "")) >= since and isinstance(p.get(key), (int, float))]
    own = len(year_days) >= OWN_YEAR_DAYS
    limit = -a / b
    plausible = 5 <= limit <= 25
    h = -b * 1000 / 24
    year = round(sum(float(p[key]) for p in year_days)) if own else round(_ref_year(line)) if plausible and n >= YEAR_MIN_DAYS else None
    out: dict[str, Any] = {
        "heat_loss": round(h), "basis": "heat_pump" if key == "kwh_hp" else "heat_pump_and_panels",
        "panels": "counted" if key == "heat" else "power" if unknown else "soon",
        "limit": round(limit, 1) if plausible else None,
        "day_kwh_0": round(max(0.0, a), 1), "per_degree_kwh": round(-b, 1),
        "year_kwh": year, "year_estimated": not own if year is not None else None,
        "days": n, "area": area or None, "load": None, "load_m2": None, "year_kwh_m2": None, "class": None, "class_to": None,
    }
    if area:
        load = h * (INSIDE_T - DESIGN_T)
        out["load"], out["load_m2"] = round(load), round(load / area, 1)
        out["year_kwh_m2"] = round(year / area, 1) if year is not None else None
        out["class"], out["class_to"] = _class(load / area)
    return out
