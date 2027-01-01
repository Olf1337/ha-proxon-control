"""Monthly report: on the 1st of a month a notification with last month's heat, power, COP, costs and weather, pointing to
the month in review on the "Proxon" page (the same cards as the year in review).

Built from the day points of heat.py (one per finished day: heat of exchanger and heat pump, COP, the unit's electricity,
outdoor average, defrosts), so it needs no recorder. Shown under Notifications in Home Assistant and, when chosen in the
options, sent to a notify action (e.g. the companion app). Sent once per month (remembered across restarts), between 8 am
on the 1st and the 3rd; a button sends last month's report at once.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
import logging
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import rod as ROD
from .const import CONF_FIXED_PRICE, CONF_HEAT_COMPARE_PRICE, CONF_MONTHLY_REPORT, CONF_REPORT_NOTIFY, CONF_WEEKLY_REPORT, DOMAIN, HA_NOTICES
from .units import with_unit

_LOGGER = logging.getLogger(__name__)

MIN_DAYS = 7  # fewer days in a month: no report (just set up, or the unit was away)
SEND_HOUR = 8
LAST_DAY_TO_SEND = 3  # Home Assistant was down on the 1st: still sent on the 2nd or 3rd
WEEK_MIN_DAYS = 4  # a week with fewer days: no weekly report
LAST_WEEKDAY_TO_SEND = 2  # the weekly report on Monday, or until Wednesday when Home Assistant was down

TEXT: dict[str, dict[str, Any]] = {
    "de": {
        "months": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
        "title": "Proxon: {month}", "heat": "Wärme: **{v} kWh**", "power": "Strom: **{v} kWh**", "cop": "COP **{v}**",
        "cost": "Kosten: **{v} €**", "saved": "{v} € weniger als mit Gas", "more": "{v} € mehr als mit Gas",
        "outside": "Außen Ø **{v} °C**", "cold": "kältester Tag {v} °C am {d}", "thaw": "Abtauen: {n}-mal",
        "rod": "Heizstab: **{kwh} kWh** in {h} h", "rod_cost": "{v} €", "rod_boost": "davon Boost {h} h",
        "last_year": "Vorjahresmonat: COP {cop}, {heat} kWh Wärme", "days": "Aus {n} von {of} Tagen.",
        "page": "Alle Karten zum Monat: Seite Proxon → Rückblick.",
        "w_title": "Proxon: Woche {a} bis {b}", "w_cop_before": "Vorwoche COP {v}", "w_often": "Heizstab lief an {n} Tagen",
        "w_page": "Mehr auf der Seite Proxon → Energie.",
    },
    "en": {
        "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "title": "Proxon: {month}", "heat": "Heat: **{v} kWh**", "power": "Power: **{v} kWh**", "cop": "COP **{v}**",
        "cost": "Cost: **{v} €**", "saved": "{v} € less than with gas", "more": "{v} € more than with gas",
        "outside": "Outdoor avg. **{v} °C**", "cold": "coldest day {v} °C on {d}", "thaw": "Defrosts: {n}",
        "rod": "Immersion heater: **{kwh} kWh** in {h} h", "rod_cost": "{v} €", "rod_boost": "boost {h} h of it",
        "last_year": "Same month last year: COP {cop}, {heat} kWh of heat", "days": "From {n} of {of} days.",
        "page": "All cards of the month: Proxon page → Review.",
        "w_title": "Proxon: week {a} to {b}", "w_cop_before": "week before COP {v}", "w_often": "immersion heater ran on {n} days",
        "w_page": "More on the Proxon page → Energy.",
    },
}


def previous_month(today: date) -> tuple[int, int]:
    first = today.replace(day=1) - timedelta(days=1)
    return first.year, first.month


def _days_in(year: int, month: int) -> int:
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    return (nxt - date(year, month, 1)).days


def _electricity(p: dict) -> float | None:
    """A day's electricity of the unit (kWh), worked out from its heat and COP (like the page's year in review)."""
    if isinstance(p.get("cop"), (int, float)) and p["cop"] > 0 and isinstance(p.get("kwh"), (int, float)):
        return float(p["kwh"]) / float(p["cop"])
    return None


def summary(days: list[dict], year: int, month: int) -> dict[str, Any] | None:
    """Heat, power, COP, outdoor average, coldest day and defrosts of a month (None with fewer than MIN_DAYS days)."""
    prefix = f"{year:04d}-{month:02d}-"
    month_days = [p for p in days if isinstance(p, dict) and str(p.get("d", "")).startswith(prefix)]
    if len(month_days) < MIN_DAYS:
        return None
    heat = sum(float(p.get("kwh") or 0) for p in month_days)
    powered = [(p, e) for p in month_days if (e := _electricity(p)) is not None]
    power = sum(e for _, e in powered)
    heat_powered = sum(float(p.get("kwh") or 0) for p, _ in powered)
    temps = [(float(p["t"]), str(p["d"])) for p in month_days if isinstance(p.get("t"), (int, float))]
    cold = min(temps) if temps else None
    return {
        "year": year, "month": month, "n": len(month_days), "of": _days_in(year, month),
        "heat": round(heat), "power": round(power) if powered else None,
        "cop": round(heat_powered / power, 1) if power > 0 else None,
        "t": round(sum(t for t, _ in temps) / len(temps), 1) if temps else None,
        "cold": {"t": cold[0], "d": cold[1]} if cold else None,
        "thaw": int(sum(int(p.get("thaw") or 0) for p in month_days)),
        "rod": ROD.month_balance(month_days, prefix),
    }


def _num(v: float, d: int, lang: str) -> str:
    s = f"{v:,.{d}f}"
    return s.replace(",", " ").replace(".", ",") if lang == "de" else s.replace(",", " ")


def render(days: list[dict], year: int, month: int, language: str, price_ct: float | None = None,
           compare_ct: float | None = None) -> tuple[str, str] | None:
    """Title and message (markdown) of a month's report, or None without enough days."""
    lang = "de" if (language or "").startswith("de") else "en"
    t = TEXT[lang]
    s = summary(days, year, month)
    if s is None:
        return None
    title = t["title"].format(month=f"{t['months'][month - 1]} {year}")
    lines = [f"- {t['heat'].format(v=_num(s['heat'], 0, lang))}"]
    if s["power"] is not None:
        lines.append(f"- {t['power'].format(v=_num(s['power'], 0, lang))}"
                     + (f", {t['cop'].format(v=_num(s['cop'], 1, lang))}" if s["cop"] else ""))
        if price_ct:
            cost = s["power"] * price_ct / 100
            line = f"- {t['cost'].format(v=_num(cost, 2, lang))}"
            if compare_ct:
                diff = s["heat"] * compare_ct / 100 - cost
                line += f", {(t['saved'] if diff >= 0 else t['more']).format(v=_num(abs(diff), 0, lang))}"
            lines.append(line)
    if s["t"] is not None and s["cold"]:
        d = date.fromisoformat(s["cold"]["d"])
        lines.append(f"- {t['outside'].format(v=_num(s['t'], 1, lang))}, "
                     + t["cold"].format(v=_num(s["cold"]["t"], 1, lang), d=d.strftime("%d.%m." if lang == "de" else "%b %d")))
    if s["thaw"]:
        lines.append(f"- {t['thaw'].format(n=s['thaw'])}")
    if (rod := s.get("rod")) and rod["hours"] > 0:
        parts = [t["rod"].format(kwh=_num(rod["kwh"], 1, lang), h=_num(rod["hours"], 1, lang))]
        if rod["cost"] is not None:
            parts.append(t["rod_cost"].format(v=_num(rod["cost"], 2, lang)))
        if rod["boost_hours"] > 0:
            parts.append(t["rod_boost"].format(h=_num(rod["boost_hours"], 1, lang)))
        lines.append(f"- {', '.join(parts)}")
    if (before := summary(days, year - 1, month)) and before["cop"]:
        lines.append(f"- {t['last_year'].format(cop=_num(before['cop'], 1, lang), heat=_num(before['heat'], 0, lang))}")
    lines.append(f"\n_{t['days'].format(n=s['n'], of=s['of'])}_ {t['page']}")
    return title, "\n".join(lines)


def week_summary(days: list[dict], monday: date) -> dict[str, Any] | None:
    """Heat, power, COP, outdoor average, defrosts and the heater of the week from monday (None with too few days)."""
    span = {(monday + timedelta(days=i)).isoformat() for i in range(7)}
    week = [p for p in days if isinstance(p, dict) and p.get("d") in span]
    if len(week) < WEEK_MIN_DAYS:
        return None
    powered = [(p, e) for p in week if (e := _electricity(p)) is not None]
    power = sum(e for _, e in powered)
    heat_powered = sum(float(p.get("kwh") or 0) for p, _ in powered)
    temps = [float(p["t"]) for p in week if isinstance(p.get("t"), (int, float))]
    return {"n": len(week), "heat": round(sum(float(p.get("kwh") or 0) for p in week)), "power": round(power, 1) if powered else None,
            "cop": round(heat_powered / power, 1) if power > 0 else None, "t": round(sum(temps) / len(temps), 1) if temps else None,
            "thaw": int(sum(int(p.get("thaw") or 0) for p in week)), "rod": ROD.month_balance(week, "")}


def render_week(days: list[dict], monday: date, language: str, price_ct: float | None = None) -> tuple[str, str] | None:
    """Title and message of the weekly report for the week from monday, or None without enough days."""
    lang = "de" if (language or "").startswith("de") else "en"
    t = TEXT[lang]
    s = week_summary(days, monday)
    if s is None:
        return None
    fmt = "%d.%m." if lang == "de" else "%b %d"
    title = t["w_title"].format(a=monday.strftime(fmt), b=(monday + timedelta(days=6)).strftime(fmt))
    lines = [f"- {t['heat'].format(v=_num(s['heat'], 0, lang))}"]
    if s["power"] is not None:
        line = f"- {t['power'].format(v=_num(s['power'], 0, lang))}" + (f", {t['cop'].format(v=_num(s['cop'], 1, lang))}" if s["cop"] else "")
        if (before := week_summary(days, monday - timedelta(days=7))) and before["cop"] and s["cop"]:
            line += f" ({t['w_cop_before'].format(v=_num(before['cop'], 1, lang))})"
        lines.append(line)
        if price_ct:
            lines.append(f"- {t['cost'].format(v=_num(s['power'] * price_ct / 100, 2, lang))}")
    if s["t"] is not None:
        lines.append(f"- {t['outside'].format(v=_num(s['t'], 1, lang))}" + (f", {t['thaw'].format(n=s['thaw'])}" if s["thaw"] else ""))
    if (rod := s["rod"]) and rod["hours"] > 0:
        parts = [t["rod"].format(kwh=_num(rod["kwh"], 1, lang), h=_num(rod["hours"], 1, lang))]
        if rod["boost_hours"] > 0:
            parts.append(t["rod_boost"].format(h=_num(rod["boost_hours"], 1, lang)))
        if rod["days_on"] >= ROD.OFTEN_MIN:
            parts.append(t["w_often"].format(n=rod["days_on"]))
        lines.append(f"- {', '.join(parts)}")
    lines.append(f"\n_{t['days'].format(n=s['n'], of=7)}_ {t['w_page']}")
    return title, "\n".join(lines)


def last_monday(today: date) -> date:
    """The Monday of last week."""
    return today - timedelta(days=today.weekday() + 7)


def notify_target(entry: ConfigEntry) -> str | None:
    """The notify action reports and milestones are also sent to; not Home Assistant's own notices, they would show twice."""
    target = str(entry.options.get(CONF_REPORT_NOTIFY) or "").strip().removeprefix("notify.")
    return target if target and target != HA_NOTICES else None


class MonthlyReport:
    """Sends the report once a month; remembers the last month sent."""

    def __init__(self, hass: HomeAssistant, coordinator, entry: ConfigEntry) -> None:
        self.hass, self.coordinator, self.entry = hass, coordinator, entry
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.report")
        self._sent: str | None = None
        self._week_sent: str | None = None
        self._unsub: CALLBACK_TYPE | None = None

    async def async_load(self) -> None:
        stored = await self._store.async_load()
        self._sent = stored.get("sent") if isinstance(stored, dict) else None
        self._week_sent = stored.get("week") if isinstance(stored, dict) else None

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        self._unsub = async_track_time_change(self.hass, self._tick, minute=5, second=0)
        self.hass.async_create_task(self._async_due(dt_util.now()))  # Home Assistant started after 8 am on the 1st
        return self._stop

    @callback
    def _stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None

    async def _tick(self, now: datetime) -> None:
        await self._async_due(now)

    async def _async_due(self, now: datetime) -> None:
        await self._async_week_due(now)
        if not self.entry.options.get(CONF_MONTHLY_REPORT, True):
            return
        if now.day > LAST_DAY_TO_SEND or (now.day == 1 and now.hour < SEND_HOUR):
            return
        year, month = previous_month(now.date())
        key = f"{year:04d}-{month:02d}"
        if self._sent == key:
            return
        await self.async_send(year, month)
        self._sent = key  # also without enough days: not tried again all day
        await self._store.async_save({"sent": key, "week": self._week_sent})

    async def _async_week_due(self, now: datetime) -> None:
        if not self.entry.options.get(CONF_WEEKLY_REPORT, True):
            return
        if now.weekday() > LAST_WEEKDAY_TO_SEND or (now.weekday() == 0 and now.hour < SEND_HOUR):
            return
        monday = last_monday(now.date())
        if self._week_sent == monday.isoformat():
            return
        await self.async_send_week(monday)
        self._week_sent = monday.isoformat()  # also without enough days: not tried again
        await self._store.async_save({"sent": self._sent, "week": self._week_sent})

    async def async_send_week(self, monday: date | None = None) -> bool:
        """Last week's report as a notification; False without enough days."""
        monday = monday or last_monday(dt_util.now().date())
        done = render_week(self.coordinator.heat.days, monday, self.hass.config.language, self.entry.options.get(CONF_FIXED_PRICE))
        if done is None:
            _LOGGER.info("No weekly report for the week from %s: fewer than %s days recorded", monday, WEEK_MIN_DAYS)
            return False
        await self._notify(*done, "week")
        return True

    async def _notify(self, title: str, message: str, kind: str) -> None:
        title = with_unit(self.hass, self.entry, title)
        persistent_notification.async_create(self.hass, message, title, f"{DOMAIN}_{kind}_{self.entry.entry_id}")
        if target := notify_target(self.entry):
            try:
                await self.hass.services.async_call("notify", target,
                                                    {"title": title, "message": message.replace("**", "").replace("_", "")}, blocking=True)
            except Exception as err:  # noqa: BLE001 - a broken phone target must not stop the report in Home Assistant
                _LOGGER.warning("Report not sent to notify.%s: %s", target, err)

    async def async_send(self, year: int | None = None, month: int | None = None) -> bool:
        """Last month's report (or the given month's) as a notification; False without enough days."""
        if year is None or month is None:
            year, month = previous_month(dt_util.now().date())
        opts = self.entry.options
        done = render(self.coordinator.heat.days, year, month, self.hass.config.language, opts.get(CONF_FIXED_PRICE),
                      opts.get(CONF_HEAT_COMPARE_PRICE))
        if done is None:
            _LOGGER.info("No monthly report for %04d-%02d: fewer than %s days recorded", year, month, MIN_DAYS)
            return False
        await self._notify(*done, "report")
        return True
