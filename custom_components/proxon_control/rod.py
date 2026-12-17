"""The immersion heater's balance: how often and how long it ran, its energy and cost, and how much of it the hot-water boost
caused - per month from the day points of heat.py (fields rod, rod_h, rod_kwh, rod_ct, rod_boost_h). No Home Assistant imports.
"""
from __future__ import annotations

from typing import Any

OFTEN_DAYS = 7  # the last week ...
OFTEN_MIN = 4  # ... with the heater on at least this many days ...
OFTEN_HOURS = 0.5  # ... for at least this long each: worth a hint (the heat pump alone doesn't keep up, or the target is high)


def _f(p: dict, key: str) -> float:
    v = p.get(key)
    return float(v) if isinstance(v, (int, float)) else 0.0


def month_balance(days: list[dict], prefix: str) -> dict[str, Any] | None:
    """The heater in the days whose date starts with prefix ("2026-12-"); None when no day has heater fields."""
    month = [p for p in days if isinstance(p, dict) and str(p.get("d", "")).startswith(prefix) and "rod_h" in p]
    if not month:
        return None
    h, boost = sum(_f(p, "rod_h") for p in month), sum(_f(p, "rod_boost_h") for p in month)
    priced = [p for p in month if isinstance(p.get("rod_ct"), (int, float))]
    return {
        "kwh": round(sum(_f(p, "rod_kwh") for p in month), 2), "hours": round(h, 2), "starts": int(sum(_f(p, "rod") for p in month)),
        "cost": round(sum(_f(p, "rod_ct") for p in priced) / 100, 2) if priced else None,
        "boost_hours": round(boost, 2), "boost_share": round(100 * boost / h) if h > 0 else None,
        "days_on": sum(1 for p in month if _f(p, "rod_h") > 0), "days": len(month),
    }


def often(days: list[dict]) -> int | None:
    """Days of the last week with the heater on for a while, when that is often (OFTEN_MIN or more); else None."""
    week = [p for p in days if isinstance(p, dict) and "rod_h" in p][-OFTEN_DAYS:]
    n = sum(1 for p in week if _f(p, "rod_h") >= OFTEN_HOURS)
    return n if n >= OFTEN_MIN else None
