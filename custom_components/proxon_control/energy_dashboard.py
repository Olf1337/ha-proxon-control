"""Putting the unit into Home Assistant's energy dashboard with one click: its electricity as individual devices - the whole
unit, compressor and ventilation counted within it, and the hot-water module's estimated heat pump and heater beside it (the
unit doesn't measure those). Entries already there stay; nothing is removed. The heat has no place in the energy dashboard.
"""
from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .entity import base_id

TOTAL = "EnergieGesamt"
# energy counter, its power reading, counted within the total
DEVICES = (("EnergieGesamt", "LeistungGesamt", False), ("EnergieKompressor", "LeistungKompressor", True),
           ("EnergieLueftung", "LeistungLueftung", True), ("EnergieWarmwasserWP", "LeistungWarmwasserWP", False),
           ("EnergieHeizstab", "LeistungHeizstab", False))


def wanted(hass: HomeAssistant, coordinator) -> list[dict[str, str]]:
    """The device entries this unit offers (those whose sensors exist)."""
    from homeassistant.components.energy.data import DeviceConsumption

    reg, base = er.async_get(hass), base_id(coordinator)
    sensor = {key: reg.async_get_entity_id("sensor", DOMAIN, f"{base}_{key}") for key, _, _ in DEVICES}
    power = {rate: reg.async_get_entity_id("sensor", DOMAIN, f"{base}_{rate}") for _, rate, _ in DEVICES}
    rate_ok = "stat_rate" in DeviceConsumption.__annotations__
    out = []
    for key, rate, within in DEVICES:
        if not (eid := sensor[key]):
            continue
        item: dict[str, str] = {"stat_consumption": eid}
        if rate_ok and power[rate]:
            item["stat_rate"] = power[rate]  # type: ignore[assignment]
        if within and sensor[TOTAL]:
            item["included_in_stat"] = sensor[TOTAL]  # type: ignore[assignment]
        out.append(item)
    return out


async def async_add(hass: HomeAssistant, coordinator) -> dict[str, Any]:
    """Adds this unit's devices that aren't in the energy dashboard yet; how many were added and how many were there."""
    from homeassistant.components.energy.data import async_get_manager

    manager = await async_get_manager(hass)
    prefs = manager.data or manager.default_preferences()
    have = list(prefs.get("device_consumption", []))
    known = {d.get("stat_consumption") for d in have}
    new = [d for d in wanted(hass, coordinator) if d["stat_consumption"] not in known]
    if new:
        await manager.async_update({"device_consumption": [*have, *new]})  # type: ignore[typeddict-item]
    return {"added": len(new), "there": len(wanted(hass, coordinator)) - len(new)}
