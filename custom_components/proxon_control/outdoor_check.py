"""Outdoor sensor check: the unit's fresh air sensor (T3) against the weather service's temperature. No Home Assistant imports.

One value per hour (the mean of the hour's differences, sensor minus weather), the last LOOK kept. Only while the fans run
(standing, the sensor measures the air in the unit). With NEED hours:
- "sun": by day (DAY hours) SUN or more warmer than at night (NIGHT hours), at night close to the weather - sun on the
  sensor or the fresh air intake;
- "off": the median OFF or more away - a sensor measuring wrong, or a weather station far off.
The weather's own value is a model for the area, not a measurement at the house: hence the wide margins.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from statistics import median
from typing import Any

LOOK = timedelta(hours=72)
NEED = 36  # hours with a value
NEED_PART = 6  # of them by day and at night, for "sun"
OFF = 4.0  # K
SUN = 6.0  # K warmer by day than at night
DAY = range(11, 17)  # local hours
NIGHT = range(0, 6)


def _num(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


class OutdoorCheck:
    def __init__(self) -> None:
        self.hours: list[dict[str, Any]] = []  # {"t": iso hour, "h": local hour, "d": K}
        self._hour: datetime | None = None
        self._sum = 0.0
        self._n = 0
        self.reason: str | None = None

    def update(self, data: dict, weather: float | None, now: datetime) -> dict[str, bool]:
        """now: local time. weather: the weather service's temperature now (None: none, or too old)."""
        fresh = _num(data.get("T3Frischluft"))
        fans = _num(data.get("DrehzahlZuluft"))
        hour = now.replace(minute=0, second=0, microsecond=0)
        if self._hour is not None and hour != self._hour:
            if self._n:
                self.hours.append({"t": self._hour.isoformat(), "h": self._hour.hour, "d": round(self._sum / self._n, 2)})
            self._sum, self._n = 0.0, 0
        self._hour = hour
        if weather is not None and fresh is not None and (fans is None or fans > 0):
            self._sum += fresh - weather
            self._n += 1
        cut = (now - LOOK).isoformat()
        self.hours = [p for p in self.hours if p["t"] >= cut]
        self.reason = self._judge()
        return {"AussenfuehlerAbweichung": self.reason is not None} if fresh is not None else {}

    def _judge(self) -> str | None:
        if len(self.hours) < NEED:
            return None
        day = [p["d"] for p in self.hours if p["h"] in DAY]
        night = [p["d"] for p in self.hours if p["h"] in NIGHT]
        if len(day) >= NEED_PART and len(night) >= NEED_PART:
            d, n = median(day), median(night)
            if d - n >= SUN and abs(n) < OFF:
                return "sun"
            if abs(n) >= OFF:
                return "off"
            return None
        return "off" if abs(median(p["d"] for p in self.hours)) >= OFF else None

    def details(self) -> dict[str, Any]:
        def med(vals: list[float]) -> float | None:
            return round(median(vals), 1) if vals else None
        return {"reason": self.reason, "hours": len(self.hours),
                "difference": med([p["d"] for p in self.hours]),
                "difference_day": med([p["d"] for p in self.hours if p["h"] in DAY]),
                "difference_night": med([p["d"] for p in self.hours if p["h"] in NIGHT])}

    def dump(self) -> list[dict[str, Any]]:
        return list(self.hours)

    def load(self, stored: Any) -> None:
        if isinstance(stored, list):
            self.hours = [p for p in stored if isinstance(p, dict) and isinstance(p.get("t"), str)
                          and isinstance(p.get("h"), int) and isinstance(p.get("d"), (int, float))]
