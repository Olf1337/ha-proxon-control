"""Where the supply air's heat comes from: the heat exchanger (free, from the extract air) and the heat pump, as power,
efficiency (COP) and today's energy. No Home Assistant imports.

The unit doesn't report its air volume. The share of exchanger and heat pump needs none (supply and extract carry the same
air, so the temperature steps T3 -> T12 -> T1 say it); the power needs the air volume of the running level, which the
installer set when commissioning (see the commissioning report). Until it is entered, an estimate is used and marked so.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .registers import heat_recovery

# heat a cubic metre of air carries per kelvin: density 1.2 kg/m3 x 1005 J/(kg K), as W per (m3/h) and K
AIR_W_PER_M3H_K = 1.2 * 1005 / 3600
LEVELS = (1, 2, 3, 4)
# estimated air volume per level (m3/h) until the real one is entered: the datasheet only gives the range (150 minimum,
# 180-360 in use), not the levels, which the installer sets
DEFAULT_AIRFLOW = {1: 150.0, 2: 200.0, 3: 250.0, 4: 300.0}
MIN_COMPRESSOR_W = 50.0  # below: the compressor doesn't really run, no COP
MAX_GAP_SECONDS = 15 * 60
PANEL_HOURS = "HeizpanelLaufzeitHeute"  # NBE{room}HeizpanelLaufzeitHeute: a room's heating panel, hours today
MAX_DAYS = 400  # the days kept for the COP curve (a heating season and more)
# heat recovery trend: the last week's average against the best week before (of the last 4 months)
TREND_WEEK = 7
TREND_MIN_DAYS = 4  # days with a value needed for a week's average
TREND_LOOKBACK = 120


def _num(values: dict, key: str) -> float | None:
    v = values.get(key)
    return float(v) if isinstance(v, (int, float)) else None


def heat_now(values: dict, airflow: dict[int, float]) -> dict[str, float | None]:
    """The heat in the supply air right now. Empty while the unit doesn't ventilate or temperatures are missing."""
    t3, t12, t1 = _num(values, "T3Frischluft"), _num(values, "T12VorKondensator"), _num(values, "T1Zuluft")
    level = _num(values, "IstLuefterstufe")
    if t3 is None or t12 is None or t1 is None or level is None or int(level) not in LEVELS:
        return {}
    volume = float(airflow.get(int(level), DEFAULT_AIRFLOW[int(level)]))
    per_k = volume * AIR_W_PER_M3H_K
    hx_k, hp_k = max(0.0, t12 - t3), max(0.0, t1 - t12)  # cooling or bypass: nothing counted as heat
    out: dict[str, float | None] = {
        "LuftmengeAktuell": volume, "WaermeleistungWaermetauscher": float(round(per_k * hx_k)),
        "WaermeleistungWaermepumpe": float(round(per_k * hp_k)),
        "AnteilWaermetauscher": round(100 * hx_k / (hx_k + hp_k), 1) if hx_k + hp_k > 0.5 else None,
        "COPWaermepumpe": None, "COPGesamt": None,  # always there (the sensors exist from the start), empty while off
    }
    comp, fans = _num(values, "LeistungKompressor"), _num(values, "LeistungLueftung")
    if comp is not None and comp >= MIN_COMPRESSOR_W:
        out["COPWaermepumpe"] = round(per_k * hp_k / comp, 2)
        if fans is not None:  # like the datasheet's "COP Gesamt-Unit": all the supply air's heat for compressor and fans
            out["COPGesamt"] = round(per_k * (hx_k + hp_k) / (comp + fans), 2)
    return out


@dataclass
class HeatDay:
    day: str = ""
    seen: str | None = None
    hp_wh: float = 0.0
    hx_wh: float = 0.0
    comp_wh: float = 0.0
    fan_wh: float = 0.0
    cost_ct: float = 0.0  # what the compressor's electricity cost today (with a price)
    t_sum: float = 0.0  # outdoor temperature (fresh air) added up, for the day's average
    t_n: int = 0
    thaw_n: float = 0.0  # today's defrosts, their hours and energy (kWh), as last seen before midnight
    thaw_h: float = 0.0
    thaw_kwh: float = 0.0
    thaw_ct: float = 0.0  # what the defrosts' electricity cost today (with a price)
    rod_wh: float = 0.0  # the immersion heater today: energy (its rated power while its relay is on), cost, starts, hours,
    rod_ct: float = 0.0  # hours while the hot-water boost had released it
    rod_n: float = 0.0
    rod_h: float = 0.0
    rod_boost_h: float = 0.0
    rod_seen: bool = False  # the unit reports a heater (hot-water module): its fields go into the day points
    panel_h: dict | None = None  # the room heating panels' hours today, per room, as last seen before midnight
    rec_sum: float = 0.0  # heat recovery (%) added up while it can be measured, for the day's average
    rec_n: int = 0
    rpm: dict | None = None  # per running level: supply and extract fan speed added up, for the day's average
    yesterday: dict | None = None
    days: list | None = None  # one entry per finished day: date, outdoor average, COP whole unit and heat pump, heat


class HeatTracker:
    """Today's heat of exchanger and heat pump and the compressor's electricity (kWh), and the day's COP of the heat pump."""

    def __init__(self) -> None:
        self.d = HeatDay()

    def load(self, data) -> None:
        if isinstance(data, dict):
            self.d = HeatDay(**{k: v for k, v in data.items() if k in HeatDay.__dataclass_fields__})

    def dump(self) -> dict:
        return vars(self.d)

    def update(self, now_values: dict, values: dict, now: datetime, max_gap: float = MAX_GAP_SECONDS,
               price_ct: float | None = None) -> dict[str, float | None]:
        d, day = self.d, now.date().isoformat()
        last = datetime.fromisoformat(d.seen) if d.seen else None
        if d.day != day:
            if d.day:
                d.yesterday = self._totals()
                self._close_day()
            d.day, d.hp_wh, d.hx_wh, d.comp_wh, d.fan_wh, d.cost_ct, d.t_sum, d.t_n = day, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0
            d.thaw_n, d.thaw_h, d.thaw_kwh, d.thaw_ct, d.rec_sum, d.rec_n = 0.0, 0.0, 0.0, 0.0, 0.0, 0
            d.rod_wh, d.rod_ct, d.rod_n, d.rod_h, d.rod_boost_h = 0.0, 0.0, 0.0, 0.0, 0.0
            d.rpm, d.panel_h = {}, {}
            last = None  # the part before midnight is left out (a reading or two)
        if now_values:
            if last is not None and 0 < (now - last).total_seconds() <= max_gap:
                hours = (now - last).total_seconds() / 3600
                d.hp_wh += (now_values.get("WaermeleistungWaermepumpe") or 0.0) * hours
                d.hx_wh += (now_values.get("WaermeleistungWaermetauscher") or 0.0) * hours
                comp_wh = max(0.0, _num(values, "LeistungKompressor") or 0.0) * hours
                d.comp_wh += comp_wh
                d.fan_wh += max(0.0, _num(values, "LeistungLueftung") or 0.0) * hours
                if price_ct is not None:
                    d.cost_ct += comp_wh / 1000 * price_ct
                if values.get("T300RelaisHeizstab"):
                    rod_wh = max(0.0, _num(values, "LeistungHeizstab") or 0.0) * hours
                    d.rod_wh += rod_wh
                    if price_ct is not None:
                        d.rod_ct += rod_wh / 1000 * price_ct
            if (outdoor := _num(values, "T3Frischluft")) is not None:
                d.t_sum, d.t_n = d.t_sum + outdoor, d.t_n + 1
            level, sup, ext = _num(values, "IstLuefterstufe"), _num(values, "DrehzahlZuluft"), _num(values, "DrehzahlAbluft")
            if level is not None and int(level) in LEVELS and sup and ext and not values.get("Intensivlueftung"):
                if d.rpm is None:
                    d.rpm = {}
                acc = d.rpm.setdefault(str(int(level)), [0.0, 0.0, 0])
                acc[0], acc[1], acc[2] = acc[0] + sup, acc[1] + ext, acc[2] + 1
            if (rec := heat_recovery(values)) is not None:
                d.rec_sum, d.rec_n = d.rec_sum + rec, d.rec_n + 1
            for key, v in values.items():
                if key.endswith(PANEL_HOURS) and isinstance(v, (int, float)):
                    d.panel_h = {**(d.panel_h or {}), key[len("NBE"):-len(PANEL_HOURS)]: round(float(v), 2)}
            # the day's defrosts (counted elsewhere, reset at midnight): kept as last seen for the day's point
            for key, field in (("HeizstabStartsHeute", "rod_n"), ("HeizstabLaufzeitHeute", "rod_h"),
                               ("HeizstabBoostLaufzeitHeute", "rod_boost_h")):
                if (v := _num(values, key)) is not None:
                    setattr(d, field, v)
                    d.rod_seen = True
            for key, field in (("AbtauenStartsHeute", "thaw_n"), ("AbtauenLaufzeitHeute", "thaw_h"), ("AbtauenEnergieHeute", "thaw_kwh")):
                if (v := _num(values, key)) is not None:
                    if field == "thaw_kwh" and price_ct is not None and v > d.thaw_kwh:
                        d.thaw_ct += (v - d.thaw_kwh) * price_ct
                    setattr(d, field, v)
            d.seen = now.isoformat()
        else:
            d.seen = None
        out = {f"{k}Heute": v for k, v in self._totals().items()}
        if d.yesterday:
            out.update({f"{k}Gestern": v for k, v in d.yesterday.items()})
        out.update(recovery_trend(self.days))
        out.update(fan_trend(self.days))
        return out

    def _totals(self) -> dict[str, float | None]:
        d = self.d
        return {"WaermeWaermepumpe": round(d.hp_wh / 1000, 2), "WaermeWaermetauscher": round(d.hx_wh / 1000, 2),
                "COPWaermepumpe": round(d.hp_wh / d.comp_wh, 2) if d.comp_wh >= 100 else None,  # after some running
                # what a kWh of the heat pump's heat cost today (its electricity / its heat), with a price
                "Waermepreis": round(d.cost_ct / (d.hp_wh / 1000), 1) if d.cost_ct > 0 and d.hp_wh >= 500 else None}

    def day_point(self) -> dict | None:
        """Today so far as a point of the curves: outdoor average, COP (once the compressor has run a while), defrosts and the
        heat recovery. None without an outdoor temperature."""
        d = self.d
        if not d.t_n:
            return None
        ran = d.comp_wh >= 100
        return {"d": d.day, "t": round(d.t_sum / d.t_n, 1),
                "cop": round((d.hp_wh + d.hx_wh) / (d.comp_wh + d.fan_wh), 2) if ran else None,
                "cop_hp": round(d.hp_wh / d.comp_wh, 2) if ran else None, "kwh": round((d.hp_wh + d.hx_wh) / 1000, 1),
                "kwh_hp": round(d.hp_wh / 1000, 1),
                "el_h": {k: v for k, v in (d.panel_h or {}).items() if v > 0},
                "thaw": int(d.thaw_n), "thaw_h": round(d.thaw_h, 2), "thaw_kwh": round(d.thaw_kwh, 2),
                "thaw_ct": round(d.thaw_ct, 1) if d.thaw_ct else None,
                "rec": round(d.rec_sum / d.rec_n, 1) if d.rec_n >= 10 else None,
                **({"rod": int(d.rod_n), "rod_h": round(d.rod_h, 2), "rod_kwh": round(d.rod_wh / 1000, 2),
                    "rod_ct": round(d.rod_ct, 1) if d.rod_ct else None, "rod_boost_h": round(d.rod_boost_h, 2)}
                   if d.rod_seen else {}),
                "rpm": {k: [round(s / n), round(e / n)] for k, (s, e, n) in (d.rpm or {}).items() if n >= 30} or None}

    def _close_day(self) -> None:
        if (point := self.day_point()) is None:
            return
        days = [p for p in (self.d.days or []) if isinstance(p, dict) and p.get("d") != point["d"]]
        self.d.days = [*days, point][-MAX_DAYS:]

    @property
    def days(self) -> list[dict]:
        return list(self.d.days or [])


def recovery_trend(days: list[dict]) -> dict[str, float | None]:
    """The heat recovery of the last week against the best week before it (needs some weeks of days)."""
    recs = [p["rec"] for p in days[-TREND_LOOKBACK:] if isinstance(p, dict) and isinstance(p.get("rec"), (int, float))]
    week = recs[-TREND_WEEK:]
    if len(week) < TREND_MIN_DAYS:
        return {"WaermerueckgewinnungWoche": None, "WaermerueckgewinnungBest": None}
    before = recs[:-TREND_WEEK]
    weeks = [sum(before[i:i + TREND_WEEK]) / TREND_WEEK for i in range(len(before) - TREND_WEEK + 1)]
    return {"WaermerueckgewinnungWoche": round(sum(week) / len(week), 1), "WaermerueckgewinnungBest": round(max(weeks), 1) if weeks else None}


FAN_RISE_LOOKBACK = 120


def fan_trend(days: list[dict]) -> dict[str, float | None]:
    """How much faster the fans turn now than at their best (lowest) week, at the level the unit runs most: the filters fill
    up and the fans speed up to keep the air volume. Needs some weeks of days at that level."""
    recent = [p for p in days[-FAN_RISE_LOOKBACK:] if isinstance(p, dict) and isinstance(p.get("rpm"), dict) and p["rpm"]]
    counts: dict[str, int] = {}
    for p in recent[-14:]:
        for k in p["rpm"]:
            counts[k] = counts.get(k, 0) + 1
    if not counts:
        return {"LuefterAnstieg": None, "LuefterAnstiegStufe": None}
    level = max(counts, key=lambda k: (counts[k], k))
    series = [sum(p["rpm"][level]) / 2 for p in recent if level in p["rpm"]]
    week, before = series[-TREND_WEEK:], series[:-TREND_WEEK]
    weeks = [sum(before[i:i + TREND_WEEK]) / TREND_WEEK for i in range(len(before) - TREND_WEEK + 1)]
    if len(week) < TREND_MIN_DAYS or not weeks:
        return {"LuefterAnstieg": None, "LuefterAnstiegStufe": float(level)}
    best = min(weeks)
    return {"LuefterAnstieg": round((sum(week) / len(week) - best) / best * 100, 1), "LuefterAnstiegStufe": float(level)}
