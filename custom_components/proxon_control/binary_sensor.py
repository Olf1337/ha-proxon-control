"""Filter change warning, compressor, fault, and on/off states of the unit (bypass, geothermal exchanger, PV input, ...)."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ProxonConfigEntry
from .entity import ProxonEntity, has_shower_target, room_device, watch_new_rooms
from .registers import (
    FAULT_POINTS,
    ROOM_COUNT,
    T300_FAULT_TEXT,
    fault_key,
    heating_channels,
    room_connected,
    t300_fault_texts,
    unit_filter_due,
)
from .runtime import defrosting

# warn when 30 days or less are left (estimated; the original's exact threshold wasn't found)
FILTER_WARN_HOURS = 30 * 24

# simple on/off values of the unit: key, translation key, device class, diagnostic
STATES: list[tuple[str, str, BinarySensorDeviceClass | None, bool]] = [
    ("Bypass", "bypass", BinarySensorDeviceClass.OPENING, False),
    ("Erdwaerme", "geothermal", BinarySensorDeviceClass.RUNNING, False),
    ("Magnetventil", "solenoid_valve", BinarySensorDeviceClass.OPENING, True),
    ("VorwaermeAktiv", "preheater", BinarySensorDeviceClass.RUNNING, False),
    ("PVFreigabe", "pv_enabled", None, False),
    ("PVSignalHeizstab", "pv_signal_heater", None, False),
    ("PVSignalWaermepumpe", "pv_signal_heat_pump", None, False),
    ("BedienpanelGesperrt", "panel_locked", None, True),
    ("T300RelaisKompressor", "hot_water_pump_running", BinarySensorDeviceClass.RUNNING, False),
    ("T300RelaisHeizstab", "immersion_heater_running", BinarySensorDeviceClass.RUNNING, False),
]
# values of the hot-water module: only when it is there
T300_KEYS = {"PVFreigabe", "PVSignalHeizstab", "PVSignalWaermepumpe", "T300RelaisKompressor", "T300RelaisHeizstab"}


# values come from the coordinator, nothing is fetched per entity
PARALLEL_UPDATES = 0


async def async_setup_entry(hass: HomeAssistant, entry: ProxonConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    data = coordinator.data or {}
    entities: list[BinarySensorEntity] = []
    if "FilterRestStunden" in data:
        entities.append(ProxonFilterWarning(coordinator))
    if "DrehzahlKompressor" in data:
        entities.append(ProxonCompressor(coordinator))
    if "StatusKompressor" in data:
        entities.append(ProxonDefrost(coordinator))
    if any(fault_key(p) in data for p in FAULT_POINTS):
        entities.append(ProxonFault(coordinator))
    if "HeizmodulRelais" in data:
        entities.append(ProxonHeatingElements(coordinator))
    if "BypassKlemmt" in data:
        entities.append(ProxonBypassStuck(coordinator))
    if "KuehlTaupunkt" in data:
        entities.append(ProxonCoolDew(coordinator))
    if "EinstellungenNachAusfall" in data:
        entities.append(ProxonSettingsAfterOutage(coordinator))
    if "AussenfuehlerAbweichung" in data:
        entities.append(ProxonOutdoorSensorOff(coordinator))
    entities += [
        ProxonState(coordinator, key, tk, dc, diag)
        for key, tk, dc, diag in STATES
        if key in data and (key not in T300_KEYS or "T300Betriebsart" in data)
    ]
    if has_shower_target(data):
        entities.append(ProxonHotWaterLow(coordinator))
    async_add_entities(entities)

    # each room panel's key lock (in the room's device); a room connected later gets it at the next reading
    def lock(values: dict, i: int) -> list:
        return [ProxonKeyLock(coordinator, i)] if f"NBE{i}Tastensperre" in values else []

    present = {i for i in range(1, ROOM_COUNT) if room_connected(data, i) and f"NBE{i}Tastensperre" in data}
    async_add_entities([ProxonKeyLock(coordinator, i) for i in sorted(present)])
    watch_new_rooms(entry, coordinator, async_add_entities, lock, present | {0})

    # an open window per room, seen from its falling temperature (also the main room)
    def window(values: dict, i: int) -> list:
        return [ProxonWindow(coordinator, i)] if f"NBE{i}FensterOffen" in values else []

    rooms = {i for i in range(ROOM_COUNT) if (i == 0 or room_connected(data, i)) and f"NBE{i}FensterOffen" in data}
    async_add_entities([ProxonWindow(coordinator, i) for i in sorted(rooms)])
    watch_new_rooms(entry, coordinator, async_add_entities, window, set(rooms))

    # a heating panel that heats for hours without the room getting warmer
    def stuck(values: dict, i: int) -> list:
        return [ProxonPanelStuck(coordinator, i)] if f"NBE{i}HeiztNicht" in values else []

    # mould risk per room: humid at the coldest spot of its walls for hours
    def mold(values: dict, i: int) -> list:
        return [ProxonMoldRisk(coordinator, i)] if f"NBE{i}Schimmelgefahr" in values else []

    molds = {i for i in range(ROOM_COUNT) if (i == 0 or room_connected(data, i)) and f"NBE{i}Schimmelgefahr" in data}
    async_add_entities([ProxonMoldRisk(coordinator, i) for i in sorted(molds)])
    watch_new_rooms(entry, coordinator, async_add_entities, mold, set(molds))

    panels = {i for i in range(ROOM_COUNT) if (i == 0 or room_connected(data, i)) and f"NBE{i}HeiztNicht" in data}
    async_add_entities([ProxonPanelStuck(coordinator, i) for i in sorted(panels)])
    watch_new_rooms(entry, coordinator, async_add_entities, stuck, set(panels))


class ProxonHeatingElements(ProxonEntity, BinarySensorEntity):
    """Whether the electric heating elements of the rooms heat right now (relays K1-K10 of the heating module). Which relay
    belongs to which room depends on the wiring; the switched-on relays are an attribute."""

    _attr_device_class = BinarySensorDeviceClass.HEAT

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "HeizmodulRelais", "heating_elements")

    @property
    def is_on(self) -> bool | None:
        return None if self.raw_value is None else bool(heating_channels(self.coordinator.data or {}))

    @property
    def extra_state_attributes(self) -> dict:
        return {"active_channels": heating_channels(self.coordinator.data or {})}


class ProxonState(ProxonEntity, BinarySensorEntity):
    def __init__(self, coordinator, key: str, tk: str, device_class, diag: bool) -> None:
        super().__init__(coordinator, key, tk)
        self._attr_device_class = device_class
        if diag:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        return None if self.raw_value is None else bool(self.raw_value)


class ProxonFilterWarning(ProxonEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "FilterRestStunden", "filter_change")
        self._attr_unique_id = f"{self._attr_unique_id}_warning"

    @property
    def is_on(self) -> bool | None:
        if unit_filter_due(self.coordinator.data or {}):  # the unit's own reminder: due now
            return True
        return None if self.raw_value is None else self.raw_value <= FILTER_WARN_HOURS

    @property
    def extra_state_attributes(self) -> dict:
        return {"unit_reports_due": unit_filter_due(self.coordinator.data or {})}


class ProxonCompressor(ProxonEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.RUNNING

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "DrehzahlKompressor", "compressor")
        self._attr_unique_id = f"{self._attr_unique_id}_running"

    @property
    def is_on(self) -> bool | None:
        return None if self.raw_value is None else self.raw_value > 0


class ProxonDefrost(ProxonEntity, BinarySensorEntity):
    """On while the unit defrosts its evaporator (compressor status 4; hot gas through the solenoid valve)."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Abtauen", "defrost")

    @property
    def raw_value(self) -> float | None:
        return (self.coordinator.data or {}).get("StatusKompressor")

    @property
    def is_on(self) -> bool | None:
        return defrosting(self.coordinator.data or {})


class ProxonFault(ProxonEntity, BinarySensorEntity):
    """Fault of the unit: any fault word with a bit set (known harmless notice bits left out). The words are attributes."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    # the faults over time are for the page; no need to keep them in the recorder with every change
    _unrecorded_attributes = frozenset({"history", "history_since"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Stoerung", "fault")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and any(fault_key(p) in (self.coordinator.data or {}) for p in FAULT_POINTS)

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.faults())

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        attrs: dict = {fault_key(p): f"0x{int(data[fault_key(p)]) & 0xFFFF:04X}" for p in FAULT_POINTS if isinstance(data.get(fault_key(p)), (int, float))}
        # the hot-water module names its faults (Proxon's Modbus list); the main unit's fault words have no names
        attrs["hot_water_module"] = t300_fault_texts(data, self.hass.config.language if self.hass else None)
        # a standing fault shows only now and then in the words above: the last one reported, and when
        last = self.coordinator.last_fault
        attrs["last_fault"] = {"time": last[0].isoformat(), **{k: f"0x{v:04X}" for k, v in last[1].items()}} if last else None
        # the faults over time, newest first: the hot-water module's by name, the main unit's by their fault word
        texts = T300_FAULT_TEXT["de" if ((self.hass.config.language if self.hass else None) or "").startswith("de") else "en"]
        log = self.coordinator.fault_log
        attrs["history"] = [
            {"start": e["start"], "end": e["end"], "t300": [texts.get(n, n) for n in e["t300"]], "t300_keys": list(e["t300"]),
             "unit": [f"{k.removeprefix('Fehlerwort').replace('_', ':')} 0x{v:04X}" for k, v in e["words"].items() if k != "Fehlerwort3_61"]}
            for e in reversed(log.events)
        ]
        attrs["history_since"] = log.since
        return attrs


class ProxonHotWaterLow(ProxonEntity, BinarySensorEntity):
    """On while the shower supply is below the limit set with "Shower supply: warn below" - for an automation that, say,
    switches on the hot-water boost or sends a message."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "WarmwasserKnapp", "hot_water_low")

    @property
    def available(self) -> bool:
        return super(ProxonEntity, self).available and (self.coordinator.data or {}).get("WarmwasserDuschminuten") is not None

    @property
    def is_on(self) -> bool | None:
        minutes = (self.coordinator.data or {}).get("WarmwasserDuschminuten")
        return None if minutes is None else float(minutes) < self.coordinator.shower_low_limit

    @property
    def extra_state_attributes(self) -> dict:
        return {"shower_minutes": (self.coordinator.data or {}).get("WarmwasserDuschminuten"), "limit": self.coordinator.shower_low_limit}


class ProxonKeyLock(ProxonEntity, BinarySensorEntity):
    """Whether the room panel's keys are locked. Only shown: the unit refuses setting it over the network (NO_ACCESS)."""

    def __init__(self, coordinator, room: int) -> None:
        super().__init__(coordinator, f"NBE{room}Tastensperre", "key_lock", device=room_device(coordinator, room))

    @property
    def is_on(self) -> bool | None:
        return bool(self.raw_value) if self.raw_value is not None else None


class ProxonWindow(ProxonEntity, BinarySensorEntity):
    """A window open in the room, as far as its temperature tells (it falls fast); no window contact needed."""

    _attr_device_class = BinarySensorDeviceClass.WINDOW

    def __init__(self, coordinator, room: int) -> None:
        super().__init__(coordinator, f"NBE{room}FensterOffen", "window_open", device=room_device(coordinator, room))
        self._room = room

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        return {**self.coordinator.windows.details(self._room), "heating_locked": self._room in self.coordinator._window_locked}


class ProxonCoolDew(ProxonEntity, BinarySensorEntity):
    """While cooling, the supply air close to the dew point of the rooms' air for half an hour: water can condense (cool_dew.py)."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "KuehlTaupunkt", "cooling_dew_point")

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        return {**self.coordinator.cool_dew.details(), "cooling_paused": self.coordinator._cool_paused_at is not None}


class ProxonBypassStuck(ProxonEntity, BinarySensorEntity):
    """The bypass flap stays closed although it should open (warm house, cool fresh air) or open in the cold (bypass_watch.py)."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "BypassKlemmt", "bypass_stuck")

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.bypass_watch.details()


class ProxonSettingsAfterOutage(ProxonEntity, BinarySensorEntity):
    """After a break (power cut, no connection, Home Assistant off) the unit's settings differ from before it (outage.py).
    The settings from before are kept as a snapshot (restore_settings); action keep_settings ends it."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "EinstellungenNachAusfall", "settings_after_outage")

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        found = self.coordinator.outage.found or {}
        return {"off": found.get("off"), "on": found.get("on"), "snapshot": found.get("snapshot"),
                "changes": [dict(c) for c in self.coordinator.outage_changes]}


class ProxonOutdoorSensorOff(ProxonEntity, BinarySensorEntity):
    """The unit's outdoor (fresh air) sensor far from the weather service's temperature for days, or much warmer by day
    only (sun on it) (outdoor_check.py)."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "AussenfuehlerAbweichung", "outdoor_sensor_off")

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        outlook = getattr(self.coordinator, "outlook", None)
        return {**self.coordinator.outdoor_check.details(), "weather": outlook.weather_entity() if outlook is not None else None}


class ProxonPanelStuck(ProxonEntity, BinarySensorEntity):
    """The room's heating panel heats for hours, but the room doesn't get warmer (panel, fuse or relay to check)."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator, room: int) -> None:
        super().__init__(coordinator, f"NBE{room}HeiztNicht", "panel_not_warming", device=room_device(coordinator, room))
        self._room = room

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.panel_check.details(self._room)


class ProxonMoldRisk(ProxonEntity, BinarySensorEntity):
    """Mould risk in the room: the humidity at the coldest spot of its outside walls 80 % or more for hours (mold.py)."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator, room: int) -> None:
        super().__init__(coordinator, f"NBE{room}Schimmelgefahr", "mold_risk", device=room_device(coordinator, room))
        self._room = room

    @property
    def is_on(self) -> bool:
        return bool(self.raw_value)

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.mold.details(self._room)
