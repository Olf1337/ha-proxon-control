"""Shared base for all Proxon entities: the appliance is one device, every room panel and every weekday of the ventilation
schedule a device of its own linked to it (so rooms can be put into their areas)."""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
import re
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_BASEMENT,
    CONF_DEVICE_ID,
    CONF_UPPER_FLOOR,
    DEFAULT_ROOM_NAMES,
    DOMAIN,
    MANUFACTURER,
    MODEL,
    ROOM_MODEL,
)
from .coordinator import ProxonCoordinator
from .registers import ROOM_COUNT, room_connected, room_name_from_unit, room_target
from .schedule import read_day
from .units import unit_name

# room names that usually lie upstairs (the default until the floors are chosen in the options)
_UPPER = re.compile(r"schlaf|kind|eltern|ankleide|ober|dach|oben|\bog\b|\bdg\b|bed|kid|child|nursery|upstairs|upper|attic|loft", re.I)


# room names that usually lie in the basement
_BASEMENT = re.compile(r"keller|\bug\b|untergeschoss|souterrain|hobby|werkstatt|vorrat|basement|cellar|workshop", re.I)


def guess_floor(name: str) -> int:
    """-1 for rooms that usually lie in the basement ("Keller", "UG", hobby room, workshop), 1 for rooms that usually lie
    upstairs (bedrooms, children's rooms, "… oben"), else 0."""
    if _BASEMENT.search(name or ""):
        return -1
    return 1 if _UPPER.search(name or "") else 0


def room_name(i: int, data: dict | None = None) -> str:
    """The room's name as stored in the unit (what the Proxon app shows); a default name only if the unit has none."""
    stored = room_name_from_unit(data or {}, i)
    if stored:
        return stored
    return DEFAULT_ROOM_NAMES[i] if i < len(DEFAULT_ROOM_NAMES) else f"Raum {i + 1}"


def house_rooms(data: dict) -> list[int]:
    """The rooms the house picture shows (those with a thermostat), in order; the dashboard places its tap areas by them."""
    return [i for i in range(ROOM_COUNT) if room_connected(data, i) and room_target(data, i) is not None]


def room_floors(options: Mapping[str, Any], data: dict, rooms: Iterable[int]) -> list[int]:
    """Floor of each room (0 ground, 1 upper, -1 basement): the upper floor and the basement as chosen in the options, each
    guessed from the room names while not chosen. A room chosen for both counts as upstairs."""
    upper, basement = options.get(CONF_UPPER_FLOOR), options.get(CONF_BASEMENT)
    out = []
    for i in rooms:
        guess = guess_floor(room_name(i, data))
        up = str(i) in upper if upper is not None else guess == 1
        down = str(i) in basement if basement is not None else guess == -1
        out.append(1 if up else -1 if down else 0)
    return out


def base_id(coordinator: ProxonCoordinator) -> str:
    entry = coordinator.entry
    return entry.unique_id or entry.entry_id


# Home Assistant 2026.10 links a device to its parent by the parent's device id (via_device_id); older versions by its identifier
VIA_DEVICE_ID = "via_device_id" in DeviceInfo.__annotations__


def _via(coordinator: ProxonCoordinator) -> dict:
    if VIA_DEVICE_ID and coordinator.device_id:
        return {"via_device_id": coordinator.device_id}
    return {"via_device": (DOMAIN, base_id(coordinator))}


def room_identifier(coordinator: ProxonCoordinator, room: int) -> tuple[str, str]:
    return (DOMAIN, f"{base_id(coordinator)}_room{room}")


def room_device(coordinator: ProxonCoordinator, room: int) -> DeviceInfo:
    """A room panel as a device of its own (can be put into the room's area)."""
    return DeviceInfo(
        identifiers={room_identifier(coordinator, room)},
        manufacturer=MANUFACTURER,
        model=ROOM_MODEL,
        name=f"{unit_name(coordinator.entry)} {room_name(room, coordinator.data)}",
        **_via(coordinator),
    )


def schedule_device(coordinator: ProxonCoordinator, day: int, day_name: str, title: str) -> DeviceInfo:
    """One weekday of the ventilation schedule as a device (its phases' times and levels)."""
    return DeviceInfo(
        identifiers={(DOMAIN, f"{base_id(coordinator)}_schedule{day}")},
        manufacturer=MANUFACTURER,
        model=MODEL,
        name=f"{unit_name(coordinator.entry)} {title} {day_name}",
        **_via(coordinator),
    )


class ProxonEntity(CoordinatorEntity[ProxonCoordinator]):
    _attr_has_entity_name = True

    def __init__(
        self, coordinator: ProxonCoordinator, key: str, translation_key: str, placeholders: dict[str, str] | None = None,
        *, device: DeviceInfo | None = None,
    ) -> None:
        super().__init__(coordinator)
        entry = coordinator.entry
        base = base_id(coordinator)
        self._key = key
        self._attr_unique_id = f"{base}_{key}"
        self._attr_translation_key = translation_key
        if placeholders:
            self._attr_translation_placeholders = placeholders
        if device is not None:
            self._attr_device_info = device
            return
        version = (coordinator.data or {}).get("FirmwareVersion")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, base)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name=unit_name(entry),
            serial_number=entry.data.get(CONF_DEVICE_ID),
            sw_version=str(int(version)) if version is not None else None,
        )

    @property
    def raw_value(self) -> float | None:
        """The unit's value for this entity's key (not called `value`: some entity types use that name themselves)."""
        return (self.coordinator.data or {}).get(self._key)

    @property
    def available(self) -> bool:
        return super().available and self.raw_value is not None


class ProxonEnergyEntity(ProxonEntity):
    """Entities whose values live in a manager, not in the unit: the hot-water energy manager (solar surplus / cheap
    electricity), summer night cooling and hot-water boost."""

    def __init__(self, coordinator, key: str, translation_key: str, manager=None) -> None:
        super().__init__(coordinator, key, translation_key)
        self.manager = manager or coordinator.energy

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.manager.add_entity_listener(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self.manager.supported


def watch_new_rooms(
    entry: ConfigEntry, coordinator: ProxonCoordinator, add: Callable[[list], None], make: Callable[[dict, int], list[Entity]],
    present: set[int],
) -> None:
    """A room the unit reports later (a room panel added or connected after the start) gets its entities at the next reading,
    without restarting Home Assistant. `present`: the rooms that already have them; `make`: a room's entities (none yet: [])."""

    @callback
    def check() -> None:
        data = coordinator.data or {}
        new: list[Entity] = []
        for i in range(ROOM_COUNT):
            if i not in present and room_connected(data, i) and (entities := make(data, i)):
                present.add(i)
                new += entities
        if new:
            add(new)

    entry.async_on_unload(coordinator.async_add_listener(check))


def add_with_schedule(entry: ConfigEntry, coordinator: ProxonCoordinator, add: Callable[[list], None], make: Callable[[], list[Entity]]) -> None:
    """The entities of the weekly schedule: now, or as soon as it has been read (after the start, or when reading it failed at first)."""
    if read_day(coordinator.data or {}, 0) is not None:
        add(make())
        return
    added = False

    @callback
    def check() -> None:
        nonlocal added
        if not added and read_day(coordinator.data or {}, 0) is not None:
            added = True
            add(make())

    entry.async_on_unload(coordinator.async_add_listener(check))


def has_shower_target(data: dict) -> bool:
    """A hot-water module whose target can be set (the T300)."""
    return "SollWassertemperatur" in data and "WarmwasserIstTemperatur" in data


def entity_ids(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, str]:
    """unique-id suffix -> entity ID, for this unit's entities (left out when disabled)."""
    base = f"{entry.unique_id or entry.entry_id}_"
    out = {}
    for ent in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        if ent.disabled_by is None and ent.unique_id.startswith(base):
            out[ent.unique_id[len(base):]] = ent.entity_id
    return out
