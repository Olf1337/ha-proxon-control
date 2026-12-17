"""Backing up what the integration learned over time: the day points (heat, COP, defrosts, the heater), the comfort days and the
learned hot-water values. As a file to download and play back (actions export_data / import_data, buttons on the page) and
every Monday automatically into <config>/proxon_control_backups (the newest KEEP files per unit kept).

Playing back only adds days the integration doesn't have (a day it has stays as it is) and learned values it hasn't learned
yet; today's running counters are never touched. The file holds no login, address or device id.
"""
from __future__ import annotations

from datetime import date, datetime
import json
import logging
from pathlib import Path
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

FORMAT = "proxon_control_backup"
VERSION = 1
FOLDER = "proxon_control_backups"
KEEP = 4
BACKUP_WEEKDAY = 0  # Monday
BACKUP_TIME = (3, 17)


class BackupError(ValueError):
    """The file is no backup of this integration (or a newer one)."""


def export(coordinator) -> dict[str, Any]:
    return {
        "format": FORMAT, "version": VERSION, "created": dt_util.now().isoformat(timespec="seconds"),
        "heat_days": list(coordinator.heat.days), "comfort_days": list(coordinator.comfort_days.days),
        "water_learned": dict(coordinator.water_learned),
    }


def _valid_day(p: Any) -> bool:
    if not isinstance(p, dict) or not isinstance(p.get("d"), str):
        return False
    try:
        date.fromisoformat(p["d"])
    except ValueError:
        return False
    return True


def merge_days(have: list[dict], new: Any, limit: int) -> tuple[list[dict], int]:
    """have plus the valid days of new whose date it lacks, sorted, the newest `limit` kept; and how many were added."""
    known = {p.get("d") for p in have if isinstance(p, dict)}
    add = {p["d"]: p for p in (new if isinstance(new, list) else []) if _valid_day(p) and p["d"] not in known}
    days = sorted([*have, *add.values()], key=lambda p: str(p.get("d")))[-limit:]
    return days, sum(1 for p in days if p.get("d") in add)


async def async_import(coordinator, data: Any) -> dict[str, int]:
    from .comfort_days import MAX_DAYS as COMFORT_MAX
    from .coordinator import WATER_LEARN_LIMITS
    from .heat import MAX_DAYS as HEAT_MAX

    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise BackupError("not a Proxon Control backup")
    if not isinstance(data.get("version"), int) or data["version"] > VERSION:
        raise BackupError("made by a newer Proxon Control")
    coordinator.heat.d.days, heat = merge_days(coordinator.heat.days, data.get("heat_days"), HEAT_MAX)
    coordinator.comfort_days.days, comfort = merge_days(coordinator.comfort_days.days, data.get("comfort_days"), COMFORT_MAX)
    learned = 0
    for key, (lo, hi) in WATER_LEARN_LIMITS.items():
        v = (data.get("water_learned") or {}).get(key) if isinstance(data.get("water_learned"), dict) else None
        if key not in coordinator.water_learned and isinstance(v, (int, float)) and lo <= v <= hi:
            coordinator.water_learned[key] = float(v)
            learned += 1
    await coordinator.async_save_now()
    coordinator.async_update_listeners()
    _LOGGER.info("Proxon backup played back: %d days, %d comfort days, %d learned values added", heat, comfort, learned)
    return {"heat_days": heat, "comfort_days": comfort, "learned": learned}


def _write(folder: Path, name: str, prefix: str, text: str) -> None:
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")
    for old in sorted(folder.glob(f"{prefix}*.json"))[:-KEEP]:
        old.unlink()


class AutoBackup:
    """Every Monday at night a file with the days into <config>/proxon_control_backups."""

    def __init__(self, hass: HomeAssistant, coordinator, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self.prefix = f"proxon-{entry_id[-6:].lower()}-"
        self.folder = Path(hass.config.path(FOLDER))

    def async_start(self) -> CALLBACK_TYPE:
        async def tick(now: datetime) -> None:
            if now.weekday() == BACKUP_WEEKDAY:
                await self.async_backup(now)
        return async_track_time_change(self.hass, tick, hour=BACKUP_TIME[0], minute=BACKUP_TIME[1], second=0)

    async def async_backup(self, now: datetime | None = None) -> Path:
        now = now or dt_util.now()
        name = f"{self.prefix}{now.date().isoformat()}.json"
        text = json.dumps(export(self.coordinator), ensure_ascii=False, separators=(",", ":"))
        await self.hass.async_add_executor_job(_write, self.folder, name, self.prefix, text)
        return self.folder / name
