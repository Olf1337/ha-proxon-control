"""Party mode: boost ventilation and every room 1 °C warmer for a few hours, then back by itself.

Switching on saves the room targets it changes (living room: its target; other rooms: their offset), raises them by 1 °C
(within the unit's limits) and starts boost ventilation (again whenever the unit's own boost duration ends,
unless somebody switched it off). After DURATION, or when switched off, it writes back what it
changed - a value someone changed during the party is left as it is - and stops boost ventilation if it still runs.
Kept on disk, so a restart in between loses nothing. Not while holiday mode is on.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .activity import async_note
from .boost_timer import BOOST as BOOST_KEY
from .boost_timer import BoostTimer
from .const import DOMAIN
from .registers import ROOM_COUNT, room_connected

_LOGGER = logging.getLogger(__name__)

DURATION = timedelta(hours=3)
WARMER = 1.0
LIVING_MAX = 28.0  # °C, the living room's target at most
OFFSET_MAX = 3.0  # K, the other rooms' offset at most (the unit's range)
CHECK = timedelta(minutes=1)


class PartyMode:
    def __init__(self, hass: HomeAssistant, coordinator, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry_id}.party")
        self._state: dict[str, Any] = {"active": False, "saved": {}, "set": {}, "until": None}
        self._lock = asyncio.Lock()
        self._timer = BoostTimer()
        self._listeners: list[CALLBACK_TYPE] = []

    async def async_load(self) -> None:
        if isinstance(data := await self._store.async_load(), dict):
            self._state = {**self._state, **data}

    @property
    def active(self) -> bool:
        return bool(self._state.get("active"))

    @property
    def until(self) -> datetime | None:
        v = self._state.get("until")
        return dt_util.parse_datetime(v) if isinstance(v, str) else None

    @callback
    def add_listener(self, update: CALLBACK_TYPE) -> CALLBACK_TYPE:
        self._listeners.append(update)
        return lambda: self._listeners.remove(update)

    def _notify(self) -> None:
        for update in list(self._listeners):
            update()

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        async def tick(now: datetime) -> None:
            await self.async_check(now)
        return async_track_time_interval(self.hass, tick, CHECK)

    async def async_check(self, now: datetime | None = None) -> None:
        if not self.active:
            return
        if (end := self.until) and (now or dt_util.utcnow()) >= end:
            try:
                await self.async_turn_off()
            except HomeAssistantError as err:  # it stays on and is tried again in a minute
                _LOGGER.warning("Party mode could not be ended, trying again: %s", err)
            return
        data = self.coordinator.data or {}
        # the unit ends boost ventilation after its own duration: started again while the party goes on
        # - not when somebody switched it off meanwhile (too loud): the rooms stay warmer, the boost stays off
        off = self._timer.update(data, now or dt_util.utcnow())
        if off == "by_hand":
            self._state["boost"] = False
            await self._store.async_save(self._state)
        elif off and self._state.get("boost") and BOOST_KEY in data:
            async with self._lock:
                if self.active and not (self.coordinator.data or {}).get(BOOST_KEY):  # not ended or started while waiting
                    try:
                        await self.coordinator.async_write(BOOST_KEY, 1)
                    except HomeAssistantError as err:
                        _LOGGER.warning("Party mode: boost ventilation could not be started again: %s", err)

    def _warmer(self) -> dict[str, float]:
        """The room values party mode writes: each 1 °C warmer, within the unit's limits."""
        data = self.coordinator.data or {}
        out: dict[str, float] = {}
        if isinstance(v := data.get("NBE0MittelTemperatur"), (int, float)):
            out["NBE0MittelTemperatur"] = min(LIVING_MAX, float(v) + WARMER)
        for n in range(1, ROOM_COUNT):
            key = f"NBE{n}OffsetTemperatur"
            if room_connected(data, n) and isinstance(v := data.get(key), (int, float)):
                out[key] = min(OFFSET_MAX, float(v) + WARMER)
        return out

    async def async_turn_on(self) -> None:
        if self.coordinator.read_only:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="party_read_only")
        if self.coordinator.holiday.active:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="party_holiday")
        async with self._lock:
            if self.active:
                return
            self._timer.reset()
            data = self.coordinator.data or {}
            warmer = self._warmer()
            saved = {k: float(data[k]) for k in warmer}
            self._state = {"active": True, "saved": saved, "set": warmer, "until": (dt_util.utcnow() + DURATION).isoformat(),
                           "boost": BOOST_KEY in data}
            await self._store.async_save(self._state)  # marked first: a failed write is put back when it ends
            for key, value in warmer.items():
                if value != saved[key]:
                    await self.coordinator.async_write(key, value)
            if BOOST_KEY in data and not data.get(BOOST_KEY):
                await self.coordinator.async_write(BOOST_KEY, 1)
            self._timer.update(self.coordinator.data or {}, dt_util.utcnow())
            async_note(self.hass, self.coordinator, "party_on")
            _LOGGER.info("Party mode on until %s, %d rooms warmer", self._state["until"], len(warmer))
        self._notify()

    async def async_turn_off(self) -> None:
        async with self._lock:
            if not self.active:
                return
            data = self.coordinator.data or {}
            saved, written = dict(self._state.get("saved") or {}), dict(self._state.get("set") or {})
            for key, value in saved.items():
                # what someone changed during the party stays as it is
                if key not in written or data.get(key) in (written[key], value):
                    if data.get(key) != value:
                        await self.coordinator.async_write(key, value)
            if data.get(BOOST_KEY):
                await self.coordinator.async_write(BOOST_KEY, 0)
            self._state = {"active": False, "saved": {}, "set": {}, "until": None, "boost": False}
            await self._store.async_save(self._state)
            async_note(self.hass, self.coordinator, "party_off")
            _LOGGER.info("Party mode off, %d values restored", len(saved))
        self._notify()
