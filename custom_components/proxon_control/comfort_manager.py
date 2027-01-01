"""Summer night cooling, hot-water boost and automatic summer/winter in Home Assistant: settings and state on disk, a check every minute, writing to the unit.

The decision rules are in comfort.py. Both features use only the unit's own values.
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import comfort as C
from .const import DOMAIN
from .registers import ROOM_COUNT as C_ROOMS

_LOGGER = logging.getLogger(__name__)
CHECK_EVERY = timedelta(minutes=1)
RETRY = timedelta(minutes=5)  # after a write that failed


class Feature:
    """One feature as the entities see it: settings, status, and a way to change the settings."""

    def __init__(self, manager: ComfortManager, settings, state, required: tuple[str, ...], cooling: bool = False) -> None:
        self._manager = manager
        self.settings = settings
        self.state = state
        self.status = C.C_OFF
        self.details: dict[str, Any] = {}
        self._required = required
        self._cooling = cooling  # needs the heat pump to cool: not on a unit that can only heat (device type 0)
        self._updates: list[CALLBACK_TYPE] = []

    @property
    def supported(self) -> bool:
        data = self._manager.coordinator.data or {}
        return all(k in data for k in self._required) and not (self._cooling and data.get("GeraeteTyp") == 0)

    @callback
    def add_entity_listener(self, update: CALLBACK_TYPE) -> CALLBACK_TYPE:
        self._updates.append(update)
        return lambda: self._updates.remove(update)

    def notify(self) -> None:
        for update in list(self._updates):
            update()

    async def async_set(self, **changes: Any) -> None:
        for key, value in changes.items():
            setattr(self.settings, key, value)
        await self._manager.async_save()
        await self._manager.async_evaluate()


class ComfortManager:
    def __init__(self, hass: HomeAssistant, coordinator, entry: ConfigEntry) -> None:
        self.hass = hass
        self.coordinator = coordinator
        self.entry = entry
        self.cooling = Feature(self, C.CoolSettings(), C.CoolState(), ("T3Frischluft", "T7Abluft", "Luefterstufe", "Betriebsart"))
        self.boost = Feature(self, C.BoostSettings(), C.BoostState(), ("E-Heizstab", "WarmwasserIstTemperatur"))
        self.boost.status = C.B_OFF
        self.season = Feature(self, C.SeasonSettings(), C.SeasonState(), ("T3Frischluft", "Betriebsart"))
        self.season.status = C.S_OFF
        self.pvcool = Feature(self, C.PVCoolSettings(), C.PVCoolState(), ("GlobalKuehlungFreigabe", "T7Abluft", "Betriebsart"), cooling=True)
        self.pvcool.status = C.PV_OFF
        self.heatlock = Feature(self, C.HeatLockSettings(), C.HeatLockState(), ("NBE0PTC",))
        self.heatlock.status = C.H_OFF
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.comfort")
        self._lock = asyncio.Lock()
        self._pending = False
        self._again_at: datetime | None = None  # a write failed: not tried again before
        self._listeners: list[Callable[[], None]] = []

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        for feature, cls_s, cls_st, key in (
            (self.cooling, C.CoolSettings, C.CoolState, "cooling"),
            (self.boost, C.BoostSettings, C.BoostState, "boost"),
            (self.season, C.SeasonSettings, C.SeasonState, "season"),
            (self.pvcool, C.PVCoolSettings, C.PVCoolState, "pvcool"),
            (self.heatlock, C.HeatLockSettings, C.HeatLockState, "heatlock"),
        ):
            part = data.get(key) or {}
            s = part.get("settings") or {}
            feature.settings = cls_s(**{k: v for k, v in s.items() if k in cls_s.__dataclass_fields__})
            feature.state = cls_st.from_dict(part.get("state") or {})

    async def async_save(self) -> None:
        await self._store.async_save({
            "cooling": {"settings": vars(self.cooling.settings), "state": self.cooling.state.to_dict()},
            "boost": {"settings": vars(self.boost.settings), "state": self.boost.state.to_dict()},
            "season": {"settings": vars(self.season.settings), "state": self.season.state.to_dict()},
            "pvcool": {"settings": vars(self.pvcool.settings), "state": self.pvcool.state.to_dict()},
            "heatlock": {"settings": vars(self.heatlock.settings), "state": self.heatlock.state.to_dict()},
        })

    @callback
    def async_start(self) -> None:
        self._listeners.append(self.coordinator.async_add_listener(self._schedule))
        self._listeners.append(async_track_time_interval(self.hass, self._tick, CHECK_EVERY, cancel_on_shutdown=True))
        # check as soon as Home Assistant runs (right away when it already does), so the status is right from the start
        self._listeners.append(async_at_started(self.hass, self._started))

    @callback
    def async_stop(self) -> None:
        while self._listeners:
            self._listeners.pop()()

    @callback
    def _started(self, hass: HomeAssistant) -> None:
        self._schedule()

    @callback
    def _tick(self, now: datetime) -> None:
        # a @callback runs in Home Assistant's event loop (a plain function would be run in a worker thread)
        self._schedule()

    @callback
    def check_soon(self) -> None:
        self._schedule()

    @callback
    def _schedule(self) -> None:
        if not self.hass.is_running or self._lock.locked() or self._pending or (self._again_at is not None and dt_util.utcnow() < self._again_at):
            return
        self._pending = True
        self.entry.async_create_background_task(self.hass, self._background(), "proxon night cooling / hot-water boost")

    async def _background(self) -> None:
        try:
            if not self._lock.locked():
                await self.async_evaluate()
        finally:
            self._pending = False

    def _holiday(self) -> bool:
        holiday = getattr(self.coordinator, "holiday", None)
        return bool(holiday and holiday.active)

    async def async_evaluate(self, now: datetime | None = None) -> None:
        if self.coordinator.read_only:  # read only: nothing may be written, so nothing is switched
            return
        async with self._lock:
            now = now or dt_util.now()
            self._again_at = None
            if not self.coordinator.last_update_success:  # no answer: what is going on stays as it is until the unit is back
                for feature, off, blocked in ((self.cooling, C.C_OFF, C.C_BLOCKED), (self.boost, C.B_OFF, C.B_BLOCKED),
                                              (self.season, C.S_OFF, C.S_BLOCKED), (self.pvcool, C.PV_OFF, C.PV_BLOCKED)):
                    feature.status = blocked if feature.settings.on else off
                    feature.notify()
                return
            data = self.coordinator.data or {}

            def num(key: str) -> float | None:
                v = data.get(key)
                return float(v) if isinstance(v, (int, float)) else None

            held = self.coordinator.held  # all automatic functions held (pause.py): decided as if they were switched off
            changed = False
            if self.cooling.supported:
                mode, kept = num("Betriebsart"), deepcopy(self.cooling.state)
                d = C.decide_cooling(
                    now, replace(self.cooling.settings, on=False) if held else self.cooling.settings, self.cooling.state, mode=None if mode is None else int(mode),
                    inside=num("T7Abluft"), outside=num("T3Frischluft"), level_now=num("Luefterstufe"),
                    boost=bool(data.get("Intensivlueftung")), holiday=self._holiday(),
                )
                self.cooling.status, self.cooling.details = C.C_BLOCKED if held and self.cooling.settings.on else d.status, d.details
                if d.level is not None:
                    changed = True
                    if not await self._write("Luefterstufe", d.level, f"night cooling: ventilation level {d.level}"):
                        self.cooling.state = kept  # as before the decision: it is made again
            if self.boost.supported:
                heater = num("E-Heizstab")
                action, status = C.decide_boost(
                    now, replace(self.boost.settings, on=False) if held else self.boost.settings, self.boost.state, water=num("WarmwasserIstTemperatur"),
                    heater_on=None if heater is None else bool(heater), holiday=self._holiday(),
                )
                self.boost.status = C.B_BLOCKED if held and self.boost.settings.on else status
                self.boost.details = {"water": num("WarmwasserIstTemperatur"), "heater_target": num("Soll-E-Heizstab-Temperatur"),
                                      "targets_before": dict(self.boost.state.saved) or None}
                targets = {k: num(k) for k in C.BOOST_TARGET_KEYS}
                if action == "on":
                    self.boost.state.active, self.boost.state.since = True, now
                    changed = True
                    raise_to = C.boost_raise(self.boost.state, targets)
                    await self.async_save()  # saved first: after a restart it still knows what to put back
                    for key, value in raise_to.items():
                        await self._write(key, value, f"hot-water boost: {key} {value:g} °C")
                    await self._write("E-Heizstab", 1, "hot-water boost: immersion heater on")
                elif action == "off":
                    kept, changed = deepcopy(self.boost.state), True
                    self.boost.state.active, self.boost.state.since, self.boost.state.last_stop = False, None, now
                    done = True
                    for key, value in C.boost_restore(self.boost.state, targets).items():
                        done = await self._write(key, value, f"hot-water boost: {key} back to {value:g} °C") and done
                    energy = getattr(self.coordinator, "energy", None)
                    if energy and energy.legionella.state.active:  # legionella protection heats on: it switches off itself
                        _LOGGER.debug("Hot-water boost done; the immersion heater stays on for the legionella protection")
                    else:
                        done = await self._write("E-Heizstab", 0, "hot-water boost: immersion heater off") and done
                    if not done:
                        self.boost.state = kept  # still to be put back
            if self.season.supported and held:
                self.season.status = C.S_BLOCKED if self.season.settings.on else C.S_OFF
            elif self.season.supported:
                mode = num("Betriebsart")
                kept = deepcopy(self.season.state)
                before = (len(self.season.state.samples), self.season.state.last_switch, self.season.state.last_mode)
                write, status, details = C.decide_season(
                    now, self.season.settings, self.season.state, mode=None if mode is None else int(mode),
                    outside=num("T3Frischluft"), holiday=self._holiday(),
                )
                self.season.status, self.season.details = status, details
                if write is not None:
                    changed = True
                    await self.async_save()  # saved first: after a restart it knows when it last switched
                    if not await self._write("Betriebsart", write, f"automatic summer/winter: mode {'Summer' if write == C.MODE_SUMMER else 'Winter'}"):
                        self.season.state = kept
                elif (len(self.season.state.samples), self.season.state.last_switch, self.season.state.last_mode) != before:
                    changed = True  # a new outdoor temperature or a mode set by hand: keep it across restarts
            if self.pvcool.supported:
                mode, released = num("Betriebsart"), num("GlobalKuehlungFreigabe")
                energy = getattr(self.coordinator, "energy", None)
                surplus = energy.surplus_w() if energy is not None else None
                kept = deepcopy(self.pvcool.state)
                action, status = C.decide_pv_cooling(
                    now, replace(self.pvcool.settings, on=False) if held else self.pvcool.settings, self.pvcool.state,
                    mode=None if mode is None else int(mode), inside=num("T7Abluft"),
                    surplus=surplus, released=None if released is None else bool(released), holiday=self._holiday(),
                )
                self.pvcool.status = C.PV_BLOCKED if held and self.pvcool.settings.on else status
                self.pvcool.details = {"inside": num("T7Abluft"), "surplus": surplus}
                if action is not None:
                    changed = True
                    await self.async_save()  # saved first: after a restart it still knows it released the cooling
                    if not await self._write("GlobalKuehlungFreigabe", 1 if action == "on" else 0, f"cooling with solar surplus: release {action}"):
                        self.pvcool.state = kept
            if self.heatlock.supported:
                room_on = {n: bool(data[f"NBE{n}PTC"]) for n in range(C_ROOMS) if isinstance(data.get(f"NBE{n}PTC"), (int, float))}
                was, kept = (self.heatlock.state.active, list(self.heatlock.state.saved)), deepcopy(self.heatlock.state)
                writes, self.heatlock.status = C.decide_heat_lock(self.heatlock.settings, self.heatlock.state, room_on)
                self.heatlock.details = {"rooms_restored_later": list(self.heatlock.state.saved)}
                if writes or (self.heatlock.state.active, self.heatlock.state.saved) != was:
                    changed = True
                    await self.async_save()  # saved first: after a restart it knows which releases to restore
                done = True
                for n, v in writes.items():
                    done = await self._write(f"NBE{n}PTC", v, f"no electric heating: room {n} release {'on' if v else 'off'}") and done
                if not done and not self.heatlock.settings.on:
                    self.heatlock.state = kept  # releases still to be given back
            if changed:
                await self.async_save()
            self.heatlock.notify()
            self.pvcool.notify()
            self.cooling.notify()
            self.boost.notify()
            self.season.notify()

    async def _write(self, key: str, value: float, what: str) -> bool:
        """False when it failed: tried again after RETRY."""
        _LOGGER.info("Proxon %s", what)
        try:
            await self.coordinator.async_write(key, value)
        except HomeAssistantError as err:
            self._again_at = dt_util.utcnow() + RETRY
            _LOGGER.warning("Proxon %s failed: %s", what, err)
            return False
        return True
