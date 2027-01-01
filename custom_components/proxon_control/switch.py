"""On/off settings: boost ventilation, cooling, hot-water heat pump, immersion heater, legionella function, weekly schedule,
the heating elements of all rooms at once. (Each room's heating element is part of its thermostat.)"""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from . import ProxonConfigEntry
from .api import HybridApi
from .const import CONF_SURPLUS_SENSOR, DOMAIN
from .demo import DemoApi
from .entity import ProxonEnergyEntity, ProxonEntity, base_id, has_shower_target, house_rooms, room_name

SWITCHES: list[tuple[str, str, int | None]] = [
    ("Intensivlueftung", "boost", None),
    ("GlobalKuehlungFreigabe", "cooling", None),
    ("T300Betriebsart", "water_heat_pump", None),
    ("E-Heizstab", "immersion_heater", None),
    ("Legionellenfunktion", "legionella", None),
    ("NachtabsenkungAktiv", "night_setback", None),
    ("ZeitprogrammAktiv", "schedule", None),
]


# one change at a time per platform: the unit allows only a few sessions, and every write is read back
PARALLEL_UPDATES = 1


async def async_setup_entry(hass: HomeAssistant, entry: ProxonConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    data = coordinator.data or {}
    entities: list[SwitchEntity] = [
        ProxonSwitch(coordinator, key, tk, room)
        for key, tk, room in SWITCHES
        # no cooling switch on units that can only heat (device type reported by the unit)
        if key in data and not (key == "GlobalKuehlungFreigabe" and data.get("GeraeteTyp") == 0)
    ]
    entities += [ProxonHolidaySwitch(coordinator), ProxonHolidayPlannedSwitch(coordinator), ProxonPauseSwitch(coordinator)]
    if "Intensivlueftung" in (coordinator.data or {}):
        entities.append(ProxonPartySwitch(coordinator))
    if house_rooms(coordinator.data or {}):
        entities.append(ProxonRoomPlanSwitch(coordinator))
    if has_shower_target(data):
        entities.append(ProxonShowerModeSwitch(coordinator))
    if any(f"NBE{i}PTC" in data for i in range(20)):
        entities.append(ProxonWindowLockSwitch(coordinator))
    if "LuftfeuchteRel" in data and "Luefterstufe" in data:
        entities.append(ProxonMoldVentSwitch(coordinator))
    if "KuehlTaupunkt" in data and "GlobalKuehlungFreigabe" in data:
        entities.append(ProxonCoolGuardSwitch(coordinator))
    if any(f"NBE{i}PTC" in data for i in house_rooms(data)):
        entities.append(ProxonAllElementsSwitch(coordinator))
    comfort = coordinator.comfort
    if comfort.cooling.supported:
        entities.append(ProxonEnergySwitch(coordinator, "on", "Nachtkuehlung", "night_cooling", comfort.cooling))
    if comfort.boost.supported:
        entities.append(ProxonEnergySwitch(coordinator, "on", "WarmwasserBoost", "hot_water_boost", comfort.boost))
    if comfort.season.supported:
        entities.append(ProxonEnergySwitch(coordinator, "on", "SaisonAutomatik", "season_auto", comfort.season))
    if comfort.pvcool.supported:
        entities.append(ProxonEnergySwitch(coordinator, "on", "PVKuehlung", "pv_cooling", comfort.pvcool))
    if comfort.heatlock.supported:
        entities.append(ProxonEnergySwitch(coordinator, "on", "HeizenSperren", "heating_lock", comfort.heatlock))
    if coordinator.energy.supported:
        entities += [ProxonEnergySwitch(coordinator, "solar_on", "SolarWarmwasser", "solar_hot_water"),
                     ProxonEnergySwitch(coordinator, "price_on", "PreisWarmwasser", "cheap_hot_water")]
    if coordinator.energy.legionella.supported:
        entities += [ProxonEnergySwitch(coordinator, "on", "LegionellenSonne", "legionella_solar",
                                        coordinator.energy.legionella),
                     ProxonEnergySwitch(coordinator, "plan_on", "LegionellenGeplant", "legionella_planned",
                                        coordinator.energy.legionella),
                     ProxonEnergySwitch(coordinator, "check", "LegionellenPruefung", "legionella_check",
                                        coordinator.energy.legionella)]
    if coordinator.link_counts is not None:
        entities.append(ProxonResendSwitch(coordinator))
    else:  # no longer in the home network: its entity goes
        reg = er.async_get(hass)
        if old := reg.async_get_entity_id("switch", DOMAIN, f"{base_id(coordinator)}_{RESEND_KEY}"):
            reg.async_remove(old)
    async_add_entities(entities)
    _watch_quick_actions(hass, entry, async_add_entities)


QUICK_KEY = "Schnellaktion_"  # + the action's id


def _watch_quick_actions(hass: HomeAssistant, entry: ProxonConfigEntry, add: AddEntitiesCallback) -> None:
    """A switch for each quick action: a new action gets one at once, a deleted one's goes (from the registry too)."""
    coordinator = entry.runtime_data
    present: set[str] = set()

    @callback
    def check() -> None:
        ids = [a["id"] for a in coordinator.quick.actions]
        if present == set(ids):
            return
        new = [i for i in ids if i not in present]
        present.clear()
        present.update(ids)
        reg, prefix = er.async_get(hass), f"{base_id(coordinator)}_{QUICK_KEY}"
        for ent in er.async_entries_for_config_entry(reg, entry.entry_id):
            if ent.domain == "switch" and ent.unique_id.startswith(prefix) and ent.unique_id.removeprefix(prefix) not in present:
                reg.async_remove(ent.entity_id)
        if new:
            add([ProxonQuickSwitch(coordinator, i) for i in new])

    check()
    entry.async_on_unload(coordinator.async_add_listener(check))


class ProxonQuickSwitch(ProxonEntity, SwitchEntity):
    """One quick action (quick.py) for wall buttons, NFC tags, widgets and dashboards: on starts it, off ends it. Named like the
    action; its entity id stays when the action is renamed or moved."""

    def __init__(self, coordinator, action_id: str) -> None:
        super().__init__(coordinator, f"{QUICK_KEY}{action_id}", "quick_action")
        self._id = action_id
        self._attr_name = (self._action or {}).get("name")

    @property
    def _action(self) -> dict[str, Any] | None:
        quick = self.coordinator.quick
        index = quick.index_of(self._id)
        return None if index is None else quick.actions[index]

    @callback
    def _handle_coordinator_update(self) -> None:
        if (action := self._action) and action["name"] != self._attr_name:
            self._attr_name = action["name"]
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self._action is not None

    @property
    def is_on(self) -> bool:
        return self.coordinator.quick.running_id == self._id

    @property
    def extra_state_attributes(self) -> dict:
        run = self.coordinator.quick.running
        return {"until": run.get("until") if run and self.is_on else None, "minutes": (self._action or {}).get("minutes")}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.quick.async_run_id(self._id)

    async def async_turn_off(self, **kwargs: Any) -> None:
        if self.is_on:
            await self.coordinator.quick.async_stop()


class ProxonSwitch(ProxonEntity, SwitchEntity):
    def __init__(self, coordinator, key: str, tk: str, room: int | None) -> None:
        super().__init__(coordinator, key, tk)

    @property
    def is_on(self) -> bool | None:
        return bool(self.raw_value) if self.raw_value is not None else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_write(self._key, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_write(self._key, 0)


class ProxonHolidaySwitch(ProxonEntity, SwitchEntity):
    """Holiday mode: lowers ventilation and temperatures and switches off hot water; switching off restores the saved values."""


    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Urlaubsmodus", "holiday")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def is_on(self) -> bool:
        return self.coordinator.holiday.active

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.holiday.add_listener(self.async_write_ha_state))

    @property
    def extra_state_attributes(self) -> dict:
        holiday = self.coordinator.holiday
        start, back = (holiday.plan_start, holiday.back_on_at) if holiday.planned and holiday.plan_end else (None, None)

        def iso(v):
            return dt_util.as_local(v).isoformat() if v else None
        return {"saved_values": holiday.saved, "plan_on_at": iso(start), "plan_off_at": iso(back),
                "open_values": len(holiday.open_values), "open_late": holiday.open_late}

    async def async_turn_on(self, **kwargs: Any) -> None:
        try:
            await self.coordinator.holiday.async_turn_on()
        finally:
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        try:
            await self.coordinator.holiday.async_turn_off()
        finally:
            self.async_write_ha_state()


class ProxonHolidayPlannedSwitch(ProxonEntity, SwitchEntity):
    """The holiday plan: holiday mode starts at the departure and ends before the return by itself."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "UrlaubGeplant", "holiday_planned")

    @property
    def available(self) -> bool:
        return True  # lives in Home Assistant, not in the unit

    @property
    def is_on(self) -> bool:
        return self.coordinator.holiday.planned

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.holiday.add_listener(self.async_write_ha_state))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.holiday.async_set_planned(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.holiday.async_set_planned(False)


class ProxonEnergySwitch(ProxonEnergyEntity, SwitchEntity):
    """Switches the use of solar surplus / cheap electricity for the hot-water store on and off."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, setting: str, key: str, tk: str, manager=None) -> None:
        super().__init__(coordinator, key, tk, manager)
        self._setting = setting

    @property
    def is_on(self) -> bool:
        return bool(getattr(self.manager.settings, self._setting))

    @property
    def extra_state_attributes(self) -> dict:
        # what the function is doing right now (shown on the dashboard tile next to on/off); nothing while it is off
        return {"status": self.manager.status} if self.is_on and self._setting != "check" else {}

    async def async_turn_on(self, **kwargs: Any) -> None:
        # like hot water with solar surplus: without a surplus sensor it would never cool, so it is refused with a hint
        if self._key == "PVKuehlung" and not self.coordinator.entry.options.get(CONF_SURPLUS_SENSOR):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="pv_cooling_needs_sensor")
        await self.manager.async_set(**{self._setting: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.manager.async_set(**{self._setting: False})


class ProxonAllElementsSwitch(ProxonEntity, SwitchEntity):
    """The heating elements of all rooms at once: on when every room's element is released; switching writes each room
    whose element differs (one write per room, like in the room's thermostat)."""


    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "WaermeelementeAlle", "all_heating_elements")

    def _rooms(self) -> list[int]:
        data = self.coordinator.data or {}
        return [i for i in house_rooms(data) if f"NBE{i}PTC" in data]

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and bool(self._rooms())

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data or {}
        rooms = self._rooms()
        return all(data.get(f"NBE{i}PTC") for i in rooms) if rooms else None

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        rooms = self._rooms()
        return {"rooms_on": [room_name(i, data) for i in rooms if data.get(f"NBE{i}PTC")],
                "rooms_off": [room_name(i, data) for i in rooms if not data.get(f"NBE{i}PTC")]}

    async def _set(self, on: bool) -> None:
        # every room is tried; the first failure is reported afterwards (the others are written anyway)
        failed: HomeAssistantError | None = None
        for i in self._rooms():
            if bool((self.coordinator.data or {}).get(f"NBE{i}PTC")) != on:
                try:
                    await self.coordinator.async_write(f"NBE{i}PTC", 1 if on else 0)
                except HomeAssistantError as err:
                    failed = failed or err
        if failed:
            raise failed

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class ProxonShowerModeSwitch(ProxonEntity, SwitchEntity, RestoreEntity):
    """Whether the page "Proxon" sets the hot water as a shower reserve (minutes) instead of a temperature. Only a choice of
    how the target is shown and set: nothing is written to the unit."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "DuschvorratModus", "shower_mode")
        self._attr_is_on = False

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None:
            self._attr_is_on = last.state == "on"

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._attr_is_on = False
        self.async_write_ha_state()



class ProxonWindowLockSwitch(ProxonEntity, SwitchEntity, RestoreEntity):
    """While a room's window is open (its temperature falls fast), its heating panel is locked and released again afterwards.
    Off: the open window is only shown."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "FensterHeizsperre", "window_lock")
        self._attr_is_on = False

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None:
            self._attr_is_on = last.state == "on"
        self.coordinator.window_lock = bool(self._attr_is_on)

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._attr_is_on = self.coordinator.window_lock = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._attr_is_on = self.coordinator.window_lock = False
        self.async_write_ha_state()


RESEND_KEY = "AnfragenWiederholen"


class ProxonResendSwitch(ProxonEntity, SwitchEntity, RestoreEntity):
    """Whether a request in the home network goes out once more when no answer comes (local.py). On unless switched off."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, RESEND_KEY, "resend_requests")
        self._attr_is_on = True

    @property
    def available(self) -> bool:
        return True  # also while the unit doesn't answer: a choice of the integration, not of the unit

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        self._set(last is None or last.state != "off")

    def _set(self, on: bool) -> None:
        self._attr_is_on = on
        if isinstance(api := self.coordinator.api, (HybridApi, DemoApi)):  # the others don't use the home network
            api.resend = on

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._set(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._set(False)
        self.async_write_ha_state()


class ProxonMoldVentSwitch(ProxonEntity, SwitchEntity, RestoreEntity):
    """While a room is at risk of mould (humid at the coldest spot of its walls), the fans run one level higher, and go back
    afterwards; in ECO Comfort, where the unit chooses the level itself, short bursts of boost ventilation instead. Off: the risk is only shown."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "SchimmelLueften", "mold_vent")
        self._attr_is_on = False

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def extra_state_attributes(self) -> dict:
        raised = self.coordinator.mold_raised
        return {"rooms_at_risk": self.coordinator.mold.at_risk(), "level_raised_from": raised[0] if raised else None,
                "airing_until": until.isoformat() if (until := self.coordinator.mold_air.until) else None}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None:
            self._attr_is_on = last.state == "on"
        self.coordinator.mold_vent = bool(self._attr_is_on)

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._attr_is_on = self.coordinator.mold_vent = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._attr_is_on = self.coordinator.mold_vent = False
        self.async_write_ha_state()


class ProxonCoolGuardSwitch(ProxonEntity, SwitchEntity, RestoreEntity):
    """While cooling brings the supply air close to the dew point (cool_dew.py), the cooling pauses for an hour at a time.
    Off: it is only shown."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "KuehlTaupunktSchutz", "cooling_dew_guard")
        self._attr_is_on = False

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def extra_state_attributes(self) -> dict:
        return {"cooling_paused": self.coordinator.cool_paused_at is not None, "margin": self.coordinator.cool_dew.margin}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None:
            self._attr_is_on = last.state == "on"
        self.coordinator.cool_guard = bool(self._attr_is_on)

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._attr_is_on = self.coordinator.cool_guard = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._attr_is_on = self.coordinator.cool_guard = False
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()  # a paused cooling goes back on


class ProxonPartySwitch(ProxonEntity, SwitchEntity):
    """Party mode: boost ventilation and every room 1 °C warmer for three hours, then back by itself (party.py)."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Partymodus", "party")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def is_on(self) -> bool:
        return self.coordinator.party.active

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.party.add_listener(self.async_write_ha_state))

    @property
    def extra_state_attributes(self) -> dict:
        until = self.coordinator.party.until
        return {"until": dt_util.as_local(until).isoformat() if until else None}

    async def async_turn_on(self, **kwargs: Any) -> None:
        try:
            await self.coordinator.party.async_turn_on()
        finally:
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        try:
            await self.coordinator.party.async_turn_off()
        finally:
            self.async_write_ha_state()


class ProxonPauseSwitch(ProxonEntity, SwitchEntity):
    """All automatic functions held (pause.py): switched on until it is switched off, with an end by the action
    proxon_control.pause_automations (or on the page)."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "AutomatikPause", "automation_pause")

    @property
    def available(self) -> bool:
        return True

    @property
    def is_on(self) -> bool:
        return self.coordinator.held

    @property
    def extra_state_attributes(self) -> dict:
        p = self.coordinator.pause
        return {"until": p.until.isoformat() if self.is_on and p.until else None}

    async def async_turn_on(self, **kwargs: Any) -> None:
        if not self.is_on:
            await self.coordinator.pause.async_start()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.pause.async_end()


class ProxonRoomPlanSwitch(ProxonEntity, SwitchEntity):
    """Room schedule: each room's comfort and setback times (room_plan.py); the plans as attributes, set with the action
    proxon_control.set_room_plan (or on the page)."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "RaumWochenplan", "room_plan")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def is_on(self) -> bool:
        return self.coordinator.room_plan.on

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.room_plan.add_listener(self.async_write_ha_state))

    @property
    def extra_state_attributes(self) -> dict:
        p = self.coordinator.room_plan
        # copies: Home Assistant compares the attributes with the last ones - the same (changed) dict would look unchanged
        return {"rooms": {k: dict(v) for k, v in p.rooms.items()}, "applied": dict(p.applied), "paused": p.paused}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.room_plan.async_set_on(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.room_plan.async_set_on(False)
