"""Switching from the demo to a real unit: nothing of the simulated unit may stay behind.

Called after the real unit's login was tested and before the entry is set up again with it. Removes the demo's entities
and devices, their recorded history and long-term statistics, everything the integration kept for the entry (runtime
counters, hot-water energy manager, comfort functions, holiday plan) and its repair notices. Of the options only those of
the look stay (DISPLAY_OPTIONS); the rest belonged to the simulated unit (rooms, shower, sensors, automations).
"""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store

from .const import DISPLAY_OPTIONS, DOMAIN
from .repairs_watch import remove_issues

_LOGGER = logging.getLogger(__name__)

# what the integration keeps per entry (Store keys f"{DOMAIN}.{entry_id}.{name}")
ENTRY_STORES = ("runtime", "energy", "comfort", "holiday", "trace")


def kept_options(entry: ConfigEntry) -> dict[str, Any]:
    """The options that survive the switch: the look of the page "Proxon" only."""
    return {k: v for k, v in entry.options.items() if k in DISPLAY_OPTIONS}


async def async_clear_demo(hass: HomeAssistant, entry: ConfigEntry) -> list[str]:
    """Remove everything of the demo (see the module's description). Returns the entity ids that were removed."""
    if entry.state is ConfigEntryState.LOADED:
        await hass.config_entries.async_unload(entry.entry_id)
    entities = er.async_get(hass)
    removed = [e.entity_id for e in er.async_entries_for_config_entry(entities, entry.entry_id)]
    for entity_id in removed:
        entities.async_remove(entity_id)
    devices = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(devices, entry.entry_id):
        devices.async_remove_device(device.id)
    await _async_forget_history(hass, removed)
    for name in ENTRY_STORES:
        await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.{name}").async_remove()
    remove_issues(hass, entry)
    return removed


async def async_forget_removed_demo(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """The demo is deleted (not switched): its history, statistics and stores go too, as with the switch. Home Assistant
    removes the entities and devices itself afterwards."""
    ids = [e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)]
    await _async_forget_history(hass, ids)
    for name in ENTRY_STORES:
        await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.{name}").async_remove()


async def _async_forget_history(hass: HomeAssistant, entity_ids: list[str]) -> None:
    """The demo's recorded states and long-term statistics (energy, costs, temperatures) - else the simulated curves would
    show up in Home Assistant's history and energy dashboard. Nothing to do without the recorder."""
    if not entity_ids or "recorder" not in hass.config.components:
        return
    try:
        await hass.services.async_call("recorder", "purge_entities", {"entity_id": entity_ids, "keep_days": 0}, blocking=True)
    except Exception:  # noqa: BLE001 - the switch goes on; what is left is only old history
        _LOGGER.warning("Proxon demo: its recorded history could not be removed", exc_info=True)
    try:
        from homeassistant.components.recorder import get_instance  # noqa: PLC0415 - only with the recorder loaded

        get_instance(hass).async_clear_statistics(entity_ids)
    except Exception:  # noqa: BLE001
        _LOGGER.warning("Proxon demo: its long-term statistics could not be removed", exc_info=True)
