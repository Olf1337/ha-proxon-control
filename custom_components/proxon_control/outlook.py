"""The week ahead: heat, power, COP, cost and defrosts of the next 7 days, from the weather forecast and this unit's own days.

The unit's days (heat.py: outdoor average, heat, COP, defrosts per day) show how it behaves at each outdoor temperature;
a straight line through them (least squares) per value, applied to the forecast's daily temperatures, gives the week
ahead. The forecast comes from a weather entity (chosen in the options, else the first one there is) through
weather.get_forecasts, refreshed every hour. The demo unit, without a weather entity, gets a simulated forecast.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime, timedelta
import logging
import math
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import CONF_CONNECTION, CONF_WEATHER_ENTITY, CONNECTION_DEMO

_LOGGER = logging.getLogger(__name__)

HEATING_LIMIT = 16.0  # °C: days warmer than this hardly need heat (the line is fitted below it)
THAW_LIMIT = 8.0  # °C: defrosts happen in cold, damp air
MIN_DAYS = 14  # days below the heating limit before there is a week ahead
MIN_SPREAD = 4.0  # K between the coldest and the warmest of them (else the line is a guess)
REFRESH = timedelta(hours=1)
DAYS_AHEAD = 7


def _line(points: list[tuple[float, float]]) -> tuple[float, float] | None:
    """Intercept and slope of the least-squares line through (x, y) points, None with fewer than two different x."""
    n = len(points)
    if n < 2:
        return None
    mx = sum(x for x, _ in points) / n
    my = sum(y for _, y in points) / n
    sxx = sum((x - mx) ** 2 for x, _ in points)
    if sxx <= 0:
        return None
    slope = sum((x - mx) * (y - my) for x, y in points) / sxx
    return my - slope * mx, slope


def fit(days: list[dict]) -> dict[str, Any] | None:
    """How heat, COP and defrosts follow the outdoor temperature on this unit's days (None while there are too few)."""
    cold = [p for p in days if isinstance(p, dict) and isinstance(p.get("t"), (int, float)) and p["t"] <= HEATING_LIMIT
            and isinstance(p.get("kwh"), (int, float))]
    if len(cold) < MIN_DAYS or max(p["t"] for p in cold) - min(p["t"] for p in cold) < MIN_SPREAD:
        return None
    heat = _line([(p["t"], p["kwh"]) for p in cold])
    cops = [(p["t"], p["cop"]) for p in cold if isinstance(p.get("cop"), (int, float)) and 0.5 < p["cop"] < 10]
    thaws = [(p["t"], p["thaw"]) for p in cold if p["t"] <= THAW_LIMIT and isinstance(p.get("thaw"), (int, float))]
    return {"heat": heat, "cop": _line(cops) if len(cops) >= MIN_DAYS // 2 else None,
            "cop_avg": sum(c for _, c in cops) / len(cops) if cops else None,
            "thaw": _line(thaws) if len(thaws) >= 5 else None, "n": len(cold),
            "t_min": min(p["t"] for p in cold), "t_max": max(p["t"] for p in cold)}


def predict(model: dict[str, Any], forecast: list[dict], price_ct: float | None = None) -> list[dict]:
    """Each forecast day: outdoor average, expected heat (kWh), COP, power (kWh), cost and defrosts."""
    out = []
    for f in forecast[:DAYS_AHEAD]:
        hi, lo = f.get("temperature"), f.get("templow")
        if not isinstance(hi, (int, float)):
            continue
        t = (hi + lo) / 2 if isinstance(lo, (int, float)) else float(hi)
        a, b = model["heat"]
        heat = max(0.0, a + b * t) if t <= HEATING_LIMIT + 2 else 0.0
        # the line only within (a little beyond) what was seen; outside it the nearest edge
        tc = min(max(t, model["t_min"] - 3), model["t_max"] + 3)
        cop = model["cop"][0] + model["cop"][1] * tc if model["cop"] else model["cop_avg"]
        cop = min(max(cop, 1.0), 8.0) if cop else None
        power = heat / cop if cop and heat > 0 else 0.0
        thaw = max(0.0, model["thaw"][0] + model["thaw"][1] * tc) if model["thaw"] and t <= THAW_LIMIT else 0.0
        day = str(f.get("datetime", ""))[:10]
        out.append({"d": day, "t": round(t, 1), "heat": round(heat, 1), "cop": round(cop, 1) if cop else None, "power": round(power, 1),
                    "cost": round(power * price_ct / 100, 2) if price_ct is not None else None, "thaw": round(thaw)})
    return out


def demo_forecast(today: date) -> list[dict]:
    """A simulated week for the demo unit: the season's temperature with a cold spell in the middle."""
    out = []
    for i in range(1, DAYS_AHEAD + 1):
        d = today + timedelta(days=i)
        season = 9 - 10 * math.cos((d.timetuple().tm_yday - 20) / 365 * 2 * math.pi)
        mid = season - 4 * math.exp(-((i - 4) ** 2) / 3)
        out.append({"datetime": d.isoformat(), "temperature": round(mid + 3, 1), "templow": round(mid - 3, 1)})
    return out


class Outlook:
    """Keeps the week ahead up to date (every hour and when the forecast's entity changes its mind)."""

    def __init__(self, hass: HomeAssistant, coordinator, entry: ConfigEntry) -> None:
        self.hass, self.coordinator, self.entry = hass, coordinator, entry
        self.days: list[dict] = []
        self.weather: str | None = None
        self.model: dict[str, Any] | None = None
        self._listeners: list[Callable[[], None]] = []
        self._unsub: CALLBACK_TYPE | None = None

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        self._unsub = async_track_time_interval(self.hass, self._tick, REFRESH)
        self.hass.async_create_task(self.async_refresh())
        return self._stop

    @callback
    def _stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None

    @callback
    def add_listener(self, update: Callable[[], None]) -> CALLBACK_TYPE:
        self._listeners.append(update)
        return lambda: self._listeners.remove(update)

    async def _tick(self, _now: datetime) -> None:
        await self.async_refresh()

    def _weather_entity(self) -> str | None:
        chosen = self.entry.options.get(CONF_WEATHER_ENTITY)
        if chosen and self.hass.states.get(chosen):
            return str(chosen)
        found = sorted(self.hass.states.async_entity_ids("weather"))
        return found[0] if found else None

    async def _forecast(self) -> list[dict]:
        self.weather = self._weather_entity()
        if self.weather is None:
            demo = self.entry.data.get(CONF_CONNECTION) == CONNECTION_DEMO
            return demo_forecast(dt_util.now().date()) if demo else []
        try:
            res = await self.hass.services.async_call("weather", "get_forecasts", {"entity_id": self.weather, "type": "daily"},
                                                      blocking=True, return_response=True)
        except Exception as err:  # noqa: BLE001 - a weather service that has no daily forecast: no week ahead
            _LOGGER.debug("No daily forecast from %s: %s", self.weather, err)
            return []
        entity = (res or {}).get(self.weather)
        found = entity.get("forecast") if isinstance(entity, dict) else None
        today = dt_util.now().date().isoformat()
        return [f for f in found if isinstance(f, dict) and str(f.get("datetime", ""))[:10] > today] if isinstance(found, list) else []

    async def async_refresh(self) -> None:
        self.model = fit(self.coordinator.heat.days)
        forecast = await self._forecast() if self.model else []
        self.days = predict(self.model, forecast, self.coordinator.energy.price_ct()) if self.model else []
        for update in list(self._listeners):
            update()
