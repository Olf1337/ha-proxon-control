"""Room schedule: each room's own comfort and setback times, which the unit itself can only do for the ventilation.

Per room: a comfort and a setback temperature, and up to two comfort periods for Monday to Friday and two for the weekend.
Every minute the room's target is set when a period starts or ends (written as the room thermostat does it) - a change by
hand in between stays until the next start or end. Kept on disk with the last target set per room. Paused while holiday
mode or party mode is on (they set the rooms themselves).
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
import logging
import re
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .registers import room_write

_LOGGER = logging.getLogger(__name__)

CHECK = timedelta(minutes=1)
MAX_PERIODS = 2
TEMP_RANGE = (10.0, 28.0)
DEFAULT = {"on": False, "comfort": 21.0, "eco": 18.0, "wd": [["06:00", "08:00"], ["17:00", "22:00"]], "we": [["08:00", "22:00"]]}
_HHMM = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _t(v: str) -> time:
    h, m = v.split(":")
    return time(int(h), int(m))


def clean(plan: dict[str, Any]) -> dict[str, Any]:
    """A room's plan as given, checked: temperatures within range, periods as "HH:MM" pairs with the start before the end."""
    out = {**DEFAULT, **{k: v for k, v in plan.items() if k in DEFAULT}}
    out["on"] = bool(out["on"])
    for key in ("comfort", "eco"):
        out[key] = round(min(max(float(out[key]), TEMP_RANGE[0]), TEMP_RANGE[1]) * 2) / 2
    for key in ("wd", "we"):
        periods = []
        for p in list(out[key])[:MAX_PERIODS]:
            if not (isinstance(p, (list, tuple)) and len(p) == 2 and all(isinstance(x, str) and _HHMM.match(x) for x in p)):
                raise ValueError(f"period {p!r}")
            if _t(p[0]) >= _t(p[1]):
                raise ValueError(f"period {p!r} ends before it starts")
            periods.append([p[0], p[1]])
        out[key] = sorted(periods)
    return out


def wanted(plan: dict[str, Any], now: datetime) -> str:
    """"comfort" within one of today's periods, else "eco"."""
    periods = plan["we" if now.weekday() >= 5 else "wd"]
    t = now.time()
    return "comfort" if any(_t(a) <= t < _t(b) for a, b in periods) else "eco"


class RoomPlan:
    def __init__(self, hass: HomeAssistant, coordinator, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry_id}.room_plan")
        self.on = False
        self.rooms: dict[str, dict[str, Any]] = {}
        self.applied: dict[str, str] = {}  # room -> "comfort" / "eco" last set
        self._listeners: list[CALLBACK_TYPE] = []

    async def async_load(self) -> None:
        data = await self._store.async_load()
        if isinstance(data, dict):
            self.on = bool(data.get("on"))
            for n, p in (data.get("rooms") or {}).items():
                try:
                    self.rooms[str(n)] = clean(p)
                except (ValueError, TypeError):
                    continue
            self.applied = {str(k): v for k, v in (data.get("applied") or {}).items() if v in ("comfort", "eco")}

    async def _save(self) -> None:
        await self._store.async_save({"on": self.on, "rooms": self.rooms, "applied": self.applied})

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
            await self.async_check()
        return async_track_time_interval(self.hass, tick, CHECK)

    @property
    def paused(self) -> bool:
        return bool(self.coordinator.holiday.active or self.coordinator.party.active or self.coordinator.held)

    async def async_set_on(self, on: bool) -> None:
        if on and self.coordinator.read_only:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="room_plan_read_only")
        self.on = on
        self.applied = {}  # switched on: every planned room is set now
        await self._save()
        await self.async_check()
        self._notify()

    async def async_set_room(self, room: int, plan: dict[str, Any]) -> None:
        try:
            cleaned = clean({**self.rooms.get(str(room), DEFAULT), **plan})
        except (ValueError, TypeError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="room_plan_invalid",
                                     translation_placeholders={"error": str(err)}) from err
        self.rooms[str(room)] = cleaned
        self.applied.pop(str(room), None)  # changed: set now
        await self._save()
        await self.async_check()
        self._notify()

    async def async_check(self, now: datetime | None = None) -> None:
        if not self.on or self.paused or self.coordinator.read_only:
            return
        now = dt_util.as_local(now or dt_util.now())
        data = self.coordinator.data or {}
        changed = False
        for n, plan in self.rooms.items():
            if not plan["on"]:
                continue
            want = wanted(plan, now)
            if self.applied.get(n) == want:
                continue
            try:
                for key, value in room_write(data, int(n), self.coordinator.clamp_target(int(n), plan[want])):
                    if data.get(key) != value:
                        await self.coordinator.async_write(key, value)
            except (KeyError, HomeAssistantError) as err:
                _LOGGER.warning("Room plan: room %s not set: %s", n, err)
                continue
            self.applied[n] = want
            changed = True
        if changed:
            await self._save()
            self._notify()
