"""Milestones: small successes with their date - heat delivered, CO₂ saved against gas, days with the integration, a cold
day mastered, the best COP day, a comfortable month, days without a fault.

Worked out from the day points (heat.py, comfort_days.py), so the date is the day a milestone was really reached, also
for those reached before this version. New ones after the first look are told once as a notification (and to the notify
action of the monthly report, if one is chosen); the first look only notes what was already reached.
"""
from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime, timedelta
import logging
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CONF_REPORT_NOTIFY, DOMAIN
from .units import is_main, with_unit

_LOGGER = logging.getLogger(__name__)

CO2_GAS, CO2_POWER = 0.201, 0.363  # kg CO₂ per kWh (as the page's year in review)
HEAT_STEPS = [1000, 5000, 10000, 25000, 50000, 100000]  # kWh of heat
CO2_STEPS = [500, 1000, 5000, 10000, 25000]  # kg CO₂ saved
DAY_STEPS = [30, 100, 365, 730, 1000]  # days with the integration
COLD_STEPS = [-5, -10, -15]  # °C day average mastered (the heat pump ran that day)
CALM_STEPS = [30, 100, 365]  # days in a row without a fault
COMFORT_SHARE = 95  # % of a month near the target in every room on average
CHECK = timedelta(hours=1)

TEXT: dict[str, dict[str, str]] = {
    "de": {"heat": "{v} kWh Wärme", "co2": "{v} CO₂ gespart", "days": "{v} Tage mit Proxon Control", "cold": "{v} °C gemeistert",
           "cop": "Bester Tag: COP {v}", "comfort": "Wohlfühlmonat {v}", "calm": "{v} Tage ohne Störung",
           "title": "Proxon – Meilenstein erreicht", "more": "Alle Meilensteine: Seite Proxon → Energie."},
    "en": {"heat": "{v} kWh of heat", "co2": "{v} CO₂ saved", "days": "{v} days with Proxon Control", "cold": "{v} °C mastered",
           "cop": "Best day: COP {v}", "comfort": "Month of comfort {v}", "calm": "{v} days without a fault",
           "title": "Proxon – milestone reached", "more": "All milestones: Proxon page → Energy."},
}


def _co2(p: dict) -> float:
    if isinstance(p.get("cop"), (int, float)) and p["cop"] > 0 and isinstance(p.get("kwh"), (int, float)):
        return p["kwh"] * CO2_GAS - p["kwh"] / p["cop"] * CO2_POWER
    return 0.0


def reached(days: list[dict], comfort: list[dict], calm_since: str | None, today: date) -> tuple[list[dict], dict | None]:
    """Every milestone reached (id, kind, value, day), and the next one with its progress (0..1)."""
    days = sorted((p for p in days if isinstance(p, dict) and isinstance(p.get("d"), str)), key=lambda p: p["d"])
    out: list[dict] = []
    nxt: list[dict] = []

    def steps(kind: str, values: Sequence[float], running: Sequence[tuple[str, float]]) -> None:
        for step in values:
            hit = next((d for d, v in running if v >= step), None)
            if hit:
                out.append({"id": f"{kind}_{step}", "kind": kind, "v": step, "d": hit})
            else:
                now = running[-1][1] if running else 0.0
                nxt.append({"id": f"{kind}_{step}", "kind": kind, "v": step, "p": max(0.0, min(1.0, now / step))})
                break

    heat = co2 = 0.0
    heat_run, co2_run = [], []
    for p in days:
        heat += float(p.get("kwh") or 0)
        co2 += _co2(p)
        heat_run.append((p["d"], heat))
        co2_run.append((p["d"], co2))
    steps("heat", HEAT_STEPS, heat_run)
    steps("co2", CO2_STEPS, co2_run)
    if days:
        first = date.fromisoformat(days[0]["d"])
        steps("days", DAY_STEPS, [((first + timedelta(days=n - 1)).isoformat(), n) for n in range(1, (today - first).days + 2)])
    for step in COLD_STEPS:  # the first day at least this cold on average, with the heat pump running
        hit = next((p for p in days if isinstance(p.get("t"), (int, float)) and p["t"] <= step and p.get("cop")), None)
        if hit:
            out.append({"id": f"cold_{step}", "kind": "cold", "v": step, "d": hit["d"]})
    cops = [p for p in days if isinstance(p.get("cop"), (int, float)) and (p.get("kwh") or 0) >= 10]
    if len(cops) >= 30:
        best = max(cops, key=lambda p: p["cop"])
        out.append({"id": "cop_best", "kind": "cop", "v": round(best["cop"], 1), "d": best["d"]})
    months: dict[str, list[float]] = {}  # month -> [hours too cold or too warm, hours counted] over all rooms
    for p in comfort:
        for v in (p.get("r") or {}).values():
            if isinstance(v, list) and len(v) == 5 and v[4] > 0:
                m = months.setdefault(str(p.get("d", ""))[:7], [0.0, 0.0])
                m[0] += v[1] + v[2]
                m[1] += v[4]
    for month, (bad, total) in sorted(months.items()):
        if month < today.isoformat()[:7] and total >= 24 * 20 and 100 * (1 - bad / total) >= COMFORT_SHARE:
            out.append({"id": "comfort_first", "kind": "comfort", "v": month, "d": f"{month}-28"})
            break
    if calm_since:
        start = date.fromisoformat(calm_since)
        steps("calm", CALM_STEPS, [((start + timedelta(days=n)).isoformat(), n) for n in range(0, (today - start).days + 1)])
    out.sort(key=lambda m: m["d"])
    return out, (max(nxt, key=lambda m: m["p"]) if nxt else None)


def label(m: dict, language: str) -> str:
    t = TEXT["de" if (language or "").startswith("de") else "en"]
    v = m["v"]
    if m["kind"] == "co2":
        v = f"{v / 1000:g} t" if v >= 1000 else f"{v} kg"
    elif m["kind"] in ("heat", "days", "calm"):
        v = f"{v:,}".replace(",", ".") if language.startswith("de") else f"{v:,}"
    elif m["kind"] == "cop" and language.startswith("de"):
        v = str(v).replace(".", ",")
    return t[m["kind"]].format(v=v)


class Milestones:
    def __init__(self, hass: HomeAssistant, coordinator, entry: ConfigEntry) -> None:
        self.hass, self.coordinator, self.entry = hass, coordinator, entry
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.milestones")
        self.told: set[str] | None = None  # None: not looked yet (the first look tells nothing)
        self.calm_since: str | None = None
        self.items: list[dict] = []
        self.next: dict | None = None
        self._listeners: list[Any] = []
        self._unsub: CALLBACK_TYPE | None = None

    async def async_load(self) -> None:
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            self.told = set(stored.get("told") or [])
            self.calm_since = stored.get("calm_since")

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        self._unsub = async_track_time_interval(self.hass, self._tick, CHECK)
        self.hass.async_create_task(self.async_check())
        return self._stop

    @callback
    def _stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None

    @callback
    def add_listener(self, update) -> CALLBACK_TYPE:
        self._listeners.append(update)
        return lambda: self._listeners.remove(update)

    async def _tick(self, _now: datetime) -> None:
        await self.async_check()

    async def async_check(self) -> None:
        today = dt_util.now().date()
        days = self.coordinator.heat.days
        if self.coordinator.faults():  # a fault now: the calm days start again
            self.calm_since = today.isoformat()
        elif self.calm_since is None:
            self.calm_since = days[0]["d"] if days else today.isoformat()
        self.items, self.next = reached(days, self.coordinator.comfort_days.days, self.calm_since, today)
        ids = {m["id"] for m in self.items}
        new = [m for m in self.items if self.told is not None and m["id"] not in self.told and m["id"] != "cop_best"]
        if self.told is not None and "cop_best" in ids:  # a new best day is told when it is a new day
            best = next(m for m in self.items if m["id"] == "cop_best")
            if f"cop_best_{best['d']}" not in self.told and any(t.startswith("cop_best_") for t in self.told):
                new.append(best)
        for m in new:
            await self._tell(m)
        self.told = (self.told or set()) | ids | {f"cop_best_{m['d']}" for m in self.items if m["id"] == "cop_best"}
        await self._store.async_save({"told": sorted(self.told), "calm_since": self.calm_since})
        for update in list(self._listeners):
            update()

    async def _tell(self, m: dict) -> None:
        lang = self.hass.config.language or "en"
        t = TEXT["de" if lang.startswith("de") else "en"]
        text = f"{label(m, lang)}\n\n{t['more']}"
        title = with_unit(self.hass, self.entry, t["title"])
        own = "" if is_main(self.hass, self.entry) else f"_{self.entry.entry_id}"
        persistent_notification.async_create(self.hass, text, title, f"{DOMAIN}_milestone_{m['id']}{own}")
        if target := self.entry.options.get(CONF_REPORT_NOTIFY):
            try:
                await self.hass.services.async_call("notify", str(target), {"title": title, "message": label(m, lang)}, blocking=True)
            except Exception as err:  # noqa: BLE001 - a broken phone target must not stop the milestones
                _LOGGER.warning("Milestone not sent to notify.%s: %s", target, err)
