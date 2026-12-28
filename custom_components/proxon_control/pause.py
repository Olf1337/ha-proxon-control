"""All automatic functions held for a while (two hours, until tomorrow, until it is ended): for the service technician, for
trying something at the unit, or to see whether it is the unit or Home Assistant that changes something.

A held function behaves as if it was switched off: what it has raised right now goes back, then it leaves the unit alone; its
own switch stays as it is. Held are night cooling and heat protection, summer/winter, the hot-water boost, solar surplus and
cheap power, legionella protection, the room plan, room limits, the mould watch, the window lock and the savings test.
Going on: what somebody has started or planned by hand (quick action, party and holiday mode, no electric heating) and the
protection against condensation while cooling. The state survives a restart.
"""
from __future__ import annotations

from datetime import datetime
import logging
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .activity import async_note
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class AutomationPause:
    def __init__(self, hass: HomeAssistant, coordinator: Any, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry_id}.pause")
        self.since: datetime | None = None  # held since (UTC); None: not held
        self.until: datetime | None = None  # None: until it is ended
        self._unsub: CALLBACK_TYPE | None = None

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.since = dt_util.parse_datetime(data.get("since") or "")
        self.until = dt_util.parse_datetime(data.get("until") or "")
        self._schedule()

    @property
    def active(self) -> bool:
        return self.since is not None and (self.until is None or dt_util.utcnow() < self.until)

    async def async_start(self, until: datetime | None = None) -> None:
        """Hold everything until then (None: until it is ended); held already: only the end changes."""
        now = dt_util.utcnow()
        until = dt_util.as_utc(until) if until else None
        if until is not None and until <= now:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="pause_in_the_past")
        if not self.active:
            self.since = now
        self.until = until
        await self._changed()
        async_note(self.hass, self.coordinator, "pause_on", until=until.isoformat() if until else None)

    async def async_end(self) -> None:
        if self.since is None:
            return
        self.since = self.until = None
        await self._changed()
        async_note(self.hass, self.coordinator, "pause_off")

    async def _changed(self) -> None:
        self._schedule()
        await self._store.async_save({"since": self.since.isoformat() if self.since else None, "until": self.until.isoformat() if self.until else None})
        _LOGGER.info("Automatic functions %s", f"held until {self.until or 'ended'}" if self.active else "running again")
        c = self.coordinator
        c.comfort.check_soon()
        c.energy.check_soon()
        self.hass.async_create_task(c.room_plan.async_check(), "proxon room plan")
        c.async_update_listeners()
        # the mould watch, window lock and room limits act on a reading
        self.hass.async_create_task(c.async_request_refresh(), "proxon reading")

    @callback
    def _schedule(self) -> None:
        self.unload()
        if self.since is not None and self.until is not None:  # past already (Home Assistant was off): right away
            self._unsub = async_track_point_in_utc_time(self.hass, self._over, self.until)

    async def _over(self, _now: datetime) -> None:
        self._unsub = None
        await self.async_end()

    @callback
    def unload(self) -> None:
        if self._unsub:
            self._unsub()
        self._unsub = None
