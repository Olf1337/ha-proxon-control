"""Holiday mode as the original app does it, with restore.

Switching on saves the current values and then sets: ventilation level 1, living room 18 °C, every other room to its lowest
value (offset −3 °C), all room heating elements off, hot-water heat pump off.
Switching off writes the saved values back in the app's order: hot-water heat pump first, after 2 seconds the immersion
heater, then the rest. The saved values are kept on disk, so a restart of Home Assistant in between loses nothing.
The unit's own operating mode 5 ("holiday") is deliberately not written: the manufacturer disabled it in app 1.7.4 and its
effect on the controller is unknown. (Sequence as documented by the ha-lan-proxon project, MIT licence.)

Holiday plan: departure and return as dates. Holiday mode switches itself on at the departure and off LEAD hours before the
return (so house and water are warm again), checked once a minute. The plan is cleared afterwards, and also when holiday
mode is switched off by hand while the plan has started it. The plan has a switch of its own ("planned"): without it the
dates stay but do nothing. Holiday mode itself can be switched on at any time, at once and without dates.

What doesn't reach the unit when holiday mode goes on (no connection at that moment) is kept as open and written later, checked
once a minute; a notice under Repairs says so when it takes longer than LATE.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .activity import async_note
from .const import DOMAIN
from .registers import ROOM_COUNT, room_connected
from .units import unit_title

_LOGGER = logging.getLogger(__name__)

HOLIDAY_LIVING_ROOM = 18.0
HOLIDAY_ROOM_OFFSET = -3
HOLIDAY_LEVEL = 1
HEAT_PUMP_KEY = "T300Betriebsart"
HEATER_KEY = "E-Heizstab"
DEFAULT_LEAD_H = 6.0  # back on this many hours before the return
PLAN_CHECK = timedelta(minutes=1)
LATE = timedelta(minutes=15)  # open values for longer than this: a notice
REFUSED_TRIES = 3  # a value the unit itself refuses this often is given up


def plan_action(now: datetime, start: datetime | None, end: datetime | None, lead_h: float, *, active: bool,
                started: bool) -> str | None:
    """What the holiday plan does now: "on" (departure reached), "off" (time to warm up before the return), "clear" (the plan
    is over or can't work) or None."""
    if start is None or end is None:
        return None
    back = end - timedelta(hours=lead_h)
    if back <= start:  # shorter than the warm-up: nothing to do
        return "clear" if now >= start else None
    if now >= back:
        return "off" if active else "clear"
    if now >= start and not active and not started:
        return "on"
    return None


class HolidayMode:
    def __init__(self, hass: HomeAssistant, coordinator, entry_id: str) -> None:
        self.coordinator = coordinator
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry_id}.holiday")
        self._state: dict[str, Any] = {"active": False, "saved": {}}
        self._lock = asyncio.Lock()
        self._plan_lock = asyncio.Lock()
        self.restore_delay = 2.0
        self._hass = hass
        self._updates: list[CALLBACK_TYPE] = []
        self._issue_id = f"holiday_open_{entry_id}"
        self._refused: dict[str, int] = {}

    async def async_load(self) -> None:
        if data := await self._store.async_load():
            self._state = data

    @property
    def active(self) -> bool:
        return bool(self._state.get("active"))

    # ---- holiday plan ----
    @property
    def plan(self) -> dict[str, Any]:
        return dict(self._state.get("plan") or {})

    def _plan_time(self, key: str) -> datetime | None:
        v = self.plan.get(key)
        try:
            return datetime.fromisoformat(v) if v else None
        except (TypeError, ValueError):
            return None

    @property
    def planned(self) -> bool:
        """Whether the plan counts. Never switched: as soon as both dates are there (plans from before 2.5.1, automations that
        only set the dates)."""
        plan = self.plan
        return bool(plan["on"]) if "on" in plan else self.plan_start is not None and self.plan_end is not None

    @property
    def plan_start(self) -> datetime | None:
        return self._plan_time("start")

    @property
    def plan_end(self) -> datetime | None:
        return self._plan_time("end")

    @property
    def lead_h(self) -> float:
        lead = self._state.get("lead_h")
        return float(lead) if isinstance(lead, (int, float)) else DEFAULT_LEAD_H

    @property
    def back_on_at(self) -> datetime | None:
        """When holiday mode goes off again by the plan (the end minus the warm-up)."""
        end = self.plan_end if self.planned else None
        return None if end is None else end - timedelta(hours=self.lead_h)

    @callback
    def add_listener(self, update: CALLBACK_TYPE) -> CALLBACK_TYPE:
        self._updates.append(update)
        return lambda: self._updates.remove(update)

    def _notify(self) -> None:
        for update in list(self._updates):
            update()

    async def async_set_plan(self, **changes: Any) -> None:
        """start / end (datetime or None) and lead_h; a changed plan starts afresh."""
        plan = self.plan
        for key in ("start", "end"):
            if key in changes:
                v = changes[key]
                plan[key] = dt_util.as_utc(v).isoformat() if v else None
        plan["started"] = False
        self._state = {**self._state, "plan": plan}
        if "lead_h" in changes:
            self._state["lead_h"] = float(changes["lead_h"])
        await self._store.async_save(self._state)
        self._notify()
        await self.async_check_plan()

    async def async_set_planned(self, on: bool) -> None:
        """Switch the plan on or off; the dates stay. Switched on with a return in the past: it starts with empty dates."""
        plan = self.plan
        if on and (end := self.plan_end) is not None and end <= dt_util.utcnow():
            plan["start"] = plan["end"] = None
        self._state = {**self._state, "plan": {**plan, "on": on, "started": False}}
        await self._store.async_save(self._state)
        self._notify()
        await self.async_check_plan()

    async def async_clear_plan(self) -> None:
        self._state = {**self._state, "plan": {}}
        await self._store.async_save(self._state)
        self._notify()

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Check the plan once a minute; returns the function that stops it."""
        @callback
        def tick(_now: datetime) -> None:
            if self.plan.get("start") or self.plan.get("end"):
                self._hass.async_create_task(self.async_check_plan(), "proxon holiday plan")
            if self.open_values:
                self._hass.async_create_task(self.async_catch_up(), "proxon holiday catch up")
        return async_track_time_interval(self._hass, tick, PLAN_CHECK, cancel_on_shutdown=True)

    async def async_check_plan(self, now: datetime | None = None) -> None:
        async with self._plan_lock:
            if not self.planned:
                return
            now = now or dt_util.utcnow()
            plan = self.plan
            action = plan_action(now, self.plan_start, self.plan_end, self.lead_h, active=self.active,
                                 started=bool(plan.get("started")))
            if action == "on":
                plan["started"] = True  # read only: tried once, not every minute
                self._state = {**self._state, "plan": plan}
                await self._store.async_save(self._state)
                _LOGGER.info("Holiday plan: departure, holiday mode on")
                try:
                    await self.async_turn_on()
                except HomeAssistantError as err:
                    _LOGGER.warning("Holiday plan: holiday mode could not be switched on completely: %s", err)
                    if not self.active and not self.coordinator.read_only:  # not even begun (no values yet): again in a minute
                        self._state = {**self._state, "plan": {**self.plan, "started": False}}
                        await self._store.async_save(self._state)
            elif action == "off":
                _LOGGER.info("Holiday plan: back soon, holiday mode off")
                try:
                    await self.async_turn_off()
                except HomeAssistantError as err:
                    _LOGGER.warning("Holiday plan: holiday mode could not be switched off: %s", err)
                    return  # tried again in a minute
                await self.async_clear_plan()
            elif action == "clear":
                await self.async_clear_plan()
            self._notify()

    @property
    def saved(self) -> dict[str, float]:
        return dict(self._state.get("saved") or {})

    def _rooms(self) -> list[int]:
        data = self.coordinator.data or {}
        return [n for n in range(1, ROOM_COUNT) if room_connected(data, n) and f"NBE{n}OffsetTemperatur" in data]

    def _profile(self) -> list[tuple[str, float]]:
        """The holiday values (without the hot-water heat pump, which is switched off last)."""
        writes: list[tuple[str, float]] = [("Luefterstufe", HOLIDAY_LEVEL), ("NBE0MittelTemperatur", HOLIDAY_LIVING_ROOM), ("NBE0PTC", 0)]
        for n in self._rooms():
            writes += [(f"NBE{n}OffsetTemperatur", HOLIDAY_ROOM_OFFSET), (f"NBE{n}PTC", 0)]
        data = self.coordinator.data or {}
        return [(k, v) for k, v in writes if k in data]

    async def async_turn_on(self) -> None:
        # read only: refused before anything is saved, so holiday mode isn't marked active without having written anything
        if self.coordinator.read_only:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="holiday_read_only")
        if not self.active:  # they end first, with their own values put back: otherwise these would be the ones from after the holiday
            await self.coordinator.quick.async_stop()
            await self.coordinator.party.async_turn_off()
        async with self._lock:
            if self.active:
                return
            data = self.coordinator.usual(self.coordinator.data or {})
            keys = [k for k, _ in self._profile()] + [k for k in (HEAT_PUMP_KEY, HEATER_KEY) if k in data]
            # keep the values saved by an earlier attempt that failed half-way
            saved = self.saved or {k: data[k] for k in keys if isinstance(data.get(k), (int, float))}
            if len(saved) < len(keys):
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="holiday_not_ready")
            # marked active before writing: if a write fails, switching off restores the saved values
            todo = [[k, v] for k, v in self._profile()] + ([[HEAT_PUMP_KEY, 0]] if HEAT_PUMP_KEY in data else [])
            self._state = {**self._state, "active": True, "saved": saved, "todo": todo, "todo_since": dt_util.utcnow().isoformat()}
            self._refused = {}
            await self._store.async_save(self._state)
            async_note(self.coordinator.hass, self.coordinator, "holiday_on")
            _LOGGER.info("Holiday mode on, %d values saved", len(saved))
            if (err := await self._write_open()) is not None:
                raise err

    # ---- values that have not reached the unit yet ----
    @property
    def open_values(self) -> list[tuple[str, float]]:
        return [(k, v) for k, v in self._state.get("todo") or []] if self.active else []

    @property
    def open_late(self) -> bool:
        """Whether values have been open for longer than LATE."""
        since = dt_util.parse_datetime(self._state.get("todo_since") or "")
        return bool(self.open_values) and since is not None and dt_util.utcnow() - since >= LATE

    async def _write_open(self, known: dict[str, Any] | None = None) -> HomeAssistantError | None:
        """Write what is open, in order; returns the first error. Without a connection the rest waits; a value the unit
        refuses doesn't hold up the others. `known`: what the unit holds already is not written again."""
        first: HomeAssistantError | None = None
        left: list[list[Any]] = []
        todo = self.open_values
        for i, (key, value) in enumerate(todo):
            if known is not None and known.get(key) == value:
                continue
            try:
                await self.coordinator.async_write(key, value)
            except HomeAssistantError as err:
                first = first or err
                if err.translation_key not in ("write_not_accepted", "write_blocked_fault"):
                    left += [[k, v] for k, v in todo[i:]]
                    break
                if err.translation_key == "write_not_accepted":
                    self._refused[key] = self._refused.get(key, 0) + 1
                    if self._refused[key] >= REFUSED_TRIES:
                        _LOGGER.warning("Holiday mode: the unit does not take over %s = %s, given up", key, value)
                        continue
                left.append([key, value])
        self._state = {**self._state, "todo": left}
        await self._store.async_save(self._state)
        return first

    async def async_catch_up(self) -> None:
        """Once a minute while values are open: write them as soon as the unit answers again, and say so when it takes long."""
        async with self._lock:
            if self.open_values and self.coordinator.last_update_success and not self.coordinator.read_only:
                await self._write_open(self.coordinator.data or {})
                if not self.open_values:
                    _LOGGER.info("Holiday mode: all values have reached the unit now")
        self._update_notice()
        self._notify()

    @callback
    def _update_notice(self) -> None:
        entry = self.coordinator.config_entry
        if not self.open_late or entry is None:
            ir.async_delete_issue(self._hass, DOMAIN, self._issue_id)
            return
        ir.async_create_issue(
            self._hass, DOMAIN, self._issue_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="holiday_open", translation_placeholders={"unit": unit_title(self._hass, entry), "count": str(len(self.open_values))})

    async def async_turn_off(self) -> None:
        async with self._lock:
            saved, was_on = self.saved, self.active
            self._state = {**self._state, "todo": []}  # nothing of the holiday is written any more
            if saved:
                if HEAT_PUMP_KEY in saved:
                    await self.coordinator.async_write(HEAT_PUMP_KEY, saved[HEAT_PUMP_KEY])
                    await asyncio.sleep(self.restore_delay)
                if HEATER_KEY in saved:
                    await self.coordinator.async_write(HEATER_KEY, saved[HEATER_KEY])
                for key, value in saved.items():
                    if key not in (HEAT_PUMP_KEY, HEATER_KEY):
                        await self.coordinator.async_write(key, value)
            # switched off (by hand or by the plan) after the plan switched it on: the plan is done
            plan = {} if self.plan.get("started") else self.plan
            self._state = {**self._state, "active": False, "saved": {}, "plan": plan}
            await self._store.async_save(self._state)
            if was_on:
                async_note(self.coordinator.hass, self.coordinator, "holiday_off")
            _LOGGER.info("Holiday mode off, %d values restored", len(saved))
        self._update_notice()
        self._notify()
