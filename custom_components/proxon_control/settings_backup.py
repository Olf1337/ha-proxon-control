"""Snapshots of the unit's own settings - room targets, the weekly ventilation schedule, mode, ventilation, hot water, night
setback, bypass and limits - to put them back after a service visit, a reset or a slip. Taken by hand (action
save_settings, button on the page) and by itself once a week; the last MAX_SNAPSHOTS are kept on disk.

Putting one back (action restore_settings) writes only what differs from now, the mode first, then the other settings,
the rooms and the schedule day by day (checked against the unit's rules like any schedule change). What the unit refuses
is reported at the end; the rest is written anyway.
"""
from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store

from .change_log import SETTINGS, differs
from .const import DOMAIN
from .registers import SCHEDULE_KEYS, room_target, room_write
from .schedule import DAYS, ScheduleError, plan_day, read_day, unit_clock

_LOGGER = logging.getLogger(__name__)

MAX_SNAPSHOTS = 10
AUTO_EVERY = timedelta(days=7)


def take(values: dict, rooms: Iterable[int], now: datetime, kind: str) -> dict[str, Any] | None:
    """A snapshot of the reading; None while it isn't complete (no mode or no schedule yet)."""
    if not isinstance(values.get("Betriebsart"), (int, float)):
        return None
    sched = {k: values[k] for k in sorted(SCHEDULE_KEYS) if isinstance(values.get(k), (int, float))}
    if not sched:
        return None
    return {
        "t": now.isoformat(), "kind": kind,
        "values": {k: float(values[k]) for k in SETTINGS if isinstance(values.get(k), (int, float))},
        "rooms": {str(n): float(t) for n in rooms if isinstance(t := room_target(values, n), (int, float))},
        "schedule": {k: float(v) for k, v in sched.items()},
    }


def diff(snap: dict[str, Any], values: dict) -> list[dict[str, Any]]:
    """What putting the snapshot back would change: item, its value now and then (schedule: per day, no values)."""
    out: list[dict[str, Any]] = []
    for k, then in snap.get("values", {}).items():
        now = values.get(k)
        if isinstance(now, (int, float)) and differs(float(now), float(then)):
            out.append({"item": k, "now": float(now), "then": float(then)})
    for n, then in snap.get("rooms", {}).items():
        now = room_target(values, int(n))
        if isinstance(now, (int, float)) and differs(float(now), float(then)):
            out.append({"item": f"room{n}", "now": float(now), "then": float(then)})
    sched = snap.get("schedule", {})
    for day in range(len(DAYS)):
        keys = [k for k in sched if k.startswith(f"ZP{day}_")]
        if any(isinstance(values.get(k), (int, float)) and differs(float(values[k]), float(sched[k])) for k in keys):
            out.append({"item": f"schedule{day}", "now": None, "then": None})
    return out


class SettingsBackup:
    def __init__(self, hass: HomeAssistant, coordinator: Any, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.settings_{entry_id}")
        self.snapshots: list[dict[str, Any]] = []  # oldest first

    async def async_load(self) -> None:
        stored = await self._store.async_load() or {}
        snaps = stored.get("snapshots") if isinstance(stored, dict) else None
        if isinstance(snaps, list):
            self.snapshots = [s for s in snaps if isinstance(s, dict) and isinstance(s.get("t"), str)][-MAX_SNAPSHOTS:]

    def _add(self, snap: dict[str, Any]) -> None:
        self.snapshots = [*self.snapshots, snap][-MAX_SNAPSHOTS:]
        self._store.async_delay_save(lambda: {"snapshots": self.snapshots}, 1)
        self.coordinator.async_update_listeners()

    def add(self, snap: dict[str, Any]) -> None:
        """Keeps a snapshot taken elsewhere (the settings from before a break, outage.py)."""
        if not any(s["t"] == snap["t"] for s in self.snapshots):
            self._add(snap)

    def get(self, t: str) -> dict[str, Any] | None:
        return next((s for s in self.snapshots if s["t"] == t), None)

    def maybe_auto(self, values: dict, rooms: Iterable[int], now: datetime) -> None:
        """Once a week by itself (called with every reading)."""
        last = max((datetime.fromisoformat(s["t"]) for s in self.snapshots if s.get("kind") == "auto"), default=None)
        if last is not None and now - last < AUTO_EVERY:
            return
        if (snap := take(values, rooms, now, "auto")) is not None:
            self._add(snap)

    def save(self, values: dict, rooms: Iterable[int], now: datetime) -> dict[str, Any]:
        snap = take(values, rooms, now, "manual")
        if snap is None:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="settings_not_loaded")
        self._add(snap)
        return snap

    def find(self, t: str) -> dict[str, Any]:
        for s in self.snapshots:
            if s["t"] == t:
                return s
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="settings_unknown", translation_placeholders={"time": t})

    async def async_restore(self, t: str) -> list[str]:
        """Writes what differs; returns the items the unit refused (empty: all put back)."""
        snap, c = self.find(t), self.coordinator
        values = dict(c.data or {})
        failed: list[str] = []
        todo = diff(snap, values)
        order = sorted(todo, key=lambda d: (d["item"] != "Betriebsart", d["item"].startswith("room"), d["item"].startswith("schedule")))
        for d in order:
            item = d["item"]
            try:
                if item.startswith("schedule"):
                    day = int(item.removeprefix("schedule"))
                    old, new = read_day(c.data or {}, day), read_day(snap["schedule"], day)
                    if old is None or new is None:
                        raise HomeAssistantError("schedule not loaded")
                    for key, step in plan_day(day, old, new, unit_clock(c.data or {}), allow_overnight=True):
                        await c.async_write(key, step)
                elif item.startswith("room"):
                    for key, target in room_write(c.data or {}, int(item.removeprefix("room")), d["then"]):
                        await c.async_write(key, target)
                else:
                    await c.async_write(item, d["then"])
            except (HomeAssistantError, ScheduleError, KeyError) as err:
                _LOGGER.warning("Putting back %s from the settings of %s failed: %s", item, t, err)
                failed.append(item)
        return failed
