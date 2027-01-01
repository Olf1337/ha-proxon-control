"""Readings: temperatures, fan speeds, CO2/humidity, boost time, filter and running hours."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import time
from typing import Any

from homeassistant.components.sensor import (
    ATTR_STATE_CLASS,
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    MATCH_ALL,
    PERCENTAGE,
    REVOLUTIONS_PER_MINUTE,
    EntityCategory,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolumeFlowRate,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import ProxonConfigEntry
from . import comfort as CF
from . import house as HOUSE
from . import legionella as L
from . import rod as ROD
from . import why as WHY
from .api import PATH_KEY
from .comfort import (
    B_ALREADY_ON,
    B_BLOCKED,
    B_HEATING,
    B_IDLE,
    B_OFF,
    B_PAUSED,
    C_BLOCKED,
    C_COOLING,
    C_IDLE,
    C_NOT_SUMMER,
    C_OFF,
    C_PROTECTING,
    C_WAITING,
    S_BLOCKED,
    S_COLLECTING,
    S_MANUAL,
    S_OFF,
    S_SUMMER,
    S_WINTER,
)
from .const import CONF_FIXED_PRICE, CONF_PRICE_SENSOR, DOMAIN, PPM
from .energy import BLOCKED, HEATING_PRICE, HEATING_SOLAR, NO_SOURCE, OFF, PAUSED, STARTING, WAITING
from .entity import ProxonEnergyEntity, ProxonEntity, add_with_schedule, base_id, room_device, watch_new_rooms
from .registers import (
    HOUR_COUNTERS,
    OPERATION_KEYS,
    ROOM_COUNT,
    element_state,
    filter_months,
    heat_recovery,
    ptc_thresholds,
    room_connected,
    room_target,
)
from .schedule import DAYS, hhmm, read_day, summary, unit_clock
from .settings_backup import diff
from .trial import STATES as TRIAL_STATES


@dataclass(frozen=True, kw_only=True)
class ProxonSensorDescription(SensorEntityDescription):
    room: int | None = None


def _temp(key: str, tk: str, room: int | None = None, diag: bool = False) -> ProxonSensorDescription:
    return ProxonSensorDescription(
        key=key,
        translation_key=tk,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        room=room,
        entity_category=EntityCategory.DIAGNOSTIC if diag else None,
    )


def _rpm(key: str, tk: str) -> ProxonSensorDescription:
    return ProxonSensorDescription(
        key=key, translation_key=tk, native_unit_of_measurement=REVOLUTIONS_PER_MINUTE,
        state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
    )


def _raw(key: str, tk: str, enabled: bool = True) -> ProxonSensorDescription:
    """A raw diagnostic value of the unit (positions, status words)."""
    return ProxonSensorDescription(
        key=key, translation_key=tk, entity_category=EntityCategory.DIAGNOSTIC, entity_registry_enabled_default=enabled,
    )


SENSORS: list[ProxonSensorDescription] = [
    *[_temp(f"NBE{i}Temperatur", "room_temperature", i) for i in range(ROOM_COUNT)],
    _temp("T3Frischluft", "outdoor_air"),
    _temp("T1Zuluft", "supply_air"),
    _temp("T7Abluft", "extract_air"),
    _temp("T4Fortluft", "exhaust_air"),
    _temp("WarmwasserIstTemperatur", "water_temperature"),
    _temp("T300VorVerdampfer", "t300_pre_evaporator", diag=True),
    _temp("T300Verdampfer", "t300_evaporator", diag=True),
    _temp("T300Kompressor", "t300_compressor", diag=True),
    _temp("WarmwasserUntenTemperatur", "water_bottom"),
    ProxonSensorDescription(
        key="KompressorLeistung", translation_key="compressor_power_percent", native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
    ),
    ProxonSensorDescription(
        key="GeraeteTyp", translation_key="device_type", device_class=SensorDeviceClass.ENUM,
        options=["heating_only", "heating_cooling"], entity_category=EntityCategory.DIAGNOSTIC,
    ),
    *[
        ProxonSensorDescription(
            key=key, translation_key=tk, native_unit_of_measurement=UnitOfPower.WATT, device_class=SensorDeviceClass.POWER,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
        )
        for key, tk in (("LeistungGesamt", "power_total"), ("LeistungKompressor", "power_compressor"), ("LeistungLueftung", "power_ventilation"),
                        # estimated (rated power while running; the unit doesn't measure the hot-water module)
                        ("LeistungWarmwasserWP", "power_hot_water_pump"), ("LeistungHeizstab", "power_immersion_heater"))
    ],
    ProxonSensorDescription(
        key="WarmwasserLadezustand", translation_key="water_charge", native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ProxonSensorDescription(
        key="WarmwasserDuschminuten", translation_key="shower_minutes", native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
    ),
    ProxonSensorDescription(
        key="AktuellerBetrieb", translation_key="operation", device_class=SensorDeviceClass.ENUM,
        options=list(OPERATION_KEYS.values()),
    ),
    # diagnostics of the heat pump / air paths
    _temp("T12VorKondensator", "t12_pre_condenser", diag=True),
    _temp("T13Kompressor", "t13_compressor", diag=True),
    # more of the heat pump (Proxon's Modbus list): the real suction gas, condenser, evaporator, superheat
    _temp("T11Sauggas", "t11_suction_gas", diag=True),
    _temp("T10Kondensator", "t10_condenser", diag=True),
    _temp("T5VorVerdampfer", "t5_pre_evaporator", diag=True),
    _temp("T6Verdampfer", "t6_evaporator", diag=True),
    _temp("T8NachVorwaerme", "t8_after_preheater", diag=True),
    *[ProxonSensorDescription(
        key=f"{side}Stufe{i}", translation_key=f"fan_{tk}_level_{i}", native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=0, entity_category=EntityCategory.DIAGNOSTIC,
    ) for side, tk in (("Zuluft", "supply"), ("Abluft", "extract")) for i in range(1, 5)],
    ProxonSensorDescription(
        key="LuefterAnstieg", translation_key="fan_rise", native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1, entity_category=EntityCategory.DIAGNOSTIC,
    ),
    *[ProxonSensorDescription(
        key=k, translation_key=tk, native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0, entity_category=EntityCategory.DIAGNOSTIC,
    ) for k, tk in (("WaermerueckgewinnungWoche", "heat_recovery_week"), ("WaermerueckgewinnungBest", "heat_recovery_best"))],
    ProxonSensorDescription(
        key="FilterAbschaltungTage", translation_key="filter_shutdown_days", native_unit_of_measurement=UnitOfTime.DAYS,
        device_class=SensorDeviceClass.DURATION,
    ),
    _temp("Verdampfungstemperatur", "evaporation_temperature", diag=True),
    *[ProxonSensorDescription(
        key=k, translation_key=tk, native_unit_of_measurement=UnitOfTemperature.KELVIN, state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1, entity_category=EntityCategory.DIAGNOSTIC,
    ) for k, tk in (("UeberhitzungIst", "superheat"), ("UeberhitzungSoll", "superheat_target"))],
    # defrost: the air pressure difference over the evaporator rises with its ice; at the threshold a defrost starts
    *[ProxonSensorDescription(
        key=k, translation_key=tk, native_unit_of_measurement=UnitOfPressure.PA, device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=1, entity_category=EntityCategory.DIAGNOSTIC,
    ) for k, tk in (("AbtauDruck", "defrost_pressure"), ("AbtauSchwelle", "defrost_threshold"))],
    ProxonSensorDescription(
        key="Vereisung", translation_key="icing", native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    *[ProxonSensorDescription(
        key=k, translation_key=tk, native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0, entity_category=EntityCategory.DIAGNOSTIC,
    ) for k, tk in (("Waermebedarf", "heat_demand"), ("KompressorMaxLeistung", "compressor_max_output"),
                    ("AbtauKompressorLeistung", "defrost_compressor_output"))],
    # the unit's defrost and supply air settings (read only)
    *[ProxonSensorDescription(
        key=k, translation_key=tk, native_unit_of_measurement=UnitOfPressure.PA, device_class=SensorDeviceClass.PRESSURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ) for k, tk in (("AbtauStartDruck20", "defrost_start_20"), ("AbtauStartDruck80", "defrost_start_80"))],
    _temp("AbtauEndeTemperatur", "defrost_stop_temperature", diag=True),
    _temp("ZuluftMaxTemperatur", "supply_max_temperature", diag=True),
    ProxonSensorDescription(
        key="AbtauSperrzeit", translation_key="defrost_lock_time", native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=SensorDeviceClass.DURATION, entity_category=EntityCategory.DIAGNOSTIC,
    ),
    _temp("T300Saugleitung", "t300_suction", diag=True),
    ProxonSensorDescription(
        key="T300LegionellenZaehler", translation_key="legionella_counter", native_unit_of_measurement=UnitOfTime.HOURS,
        suggested_unit_of_measurement=UnitOfTime.DAYS, suggested_display_precision=1, device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _rpm("T300LuefterDrehzahl", "t300_fan_rpm"),
    ProxonSensorDescription(
        key="DruckVerdampfer", translation_key="evaporator_pressure", native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE, state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=2,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    _raw("Schieberposition", "damper_position"),
    _raw("VentilHeizung", "valve_heating"),
    _raw("VentilVorwaerme", "valve_preheat"),
    _raw("VentilKuehlung", "valve_cooling"),
    # operating hours of the unit's parts (lifetime counters of the unit)
    *[
        ProxonSensorDescription(
            key=key, translation_key=f"hours_{key.removeprefix('Stunden').lower()}", native_unit_of_measurement=UnitOfTime.HOURS,
            device_class=SensorDeviceClass.DURATION, state_class=SensorStateClass.TOTAL_INCREASING,
            entity_category=EntityCategory.DIAGNOSTIC,
        )
        for key in HOUR_COUNTERS
    ],
    # today (counted in Home Assistant, yesterday as attribute)
    *[
        ProxonSensorDescription(
            key=f"{name}StartsHeute", translation_key=f"starts_today_{tk}", state_class=SensorStateClass.TOTAL_INCREASING,
        )
        for name, tk in (("Kompressor", "compressor"), ("WarmwasserKompressor", "hot_water_compressor"), ("Heizstab", "heater"),
                         ("Abtauen", "defrost"))
    ],
    ProxonSensorDescription(  # a defrost takes minutes, not hours
        key="AbtauenLaufzeitHeute", translation_key="runtime_today_defrost", native_unit_of_measurement=UnitOfTime.HOURS,
        suggested_unit_of_measurement=UnitOfTime.MINUTES, device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=0,
    ),
    *[
        ProxonSensorDescription(
            key=f"{name}LaufzeitHeute", translation_key=f"runtime_today_{tk}", native_unit_of_measurement=UnitOfTime.HOURS,
            device_class=SensorDeviceClass.DURATION, state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=1,
        )
        for name, tk in (("Kompressor", "compressor"), ("WarmwasserKompressor", "hot_water_compressor"), ("Heizstab", "heater"))
    ],
    # where the supply air's heat comes from (heat.py): air volume, heat of exchanger and heat pump, COP, today's heat
    ProxonSensorDescription(
        key="LuftmengeAktuell", translation_key="airflow_now", native_unit_of_measurement=UnitOfVolumeFlowRate.CUBIC_METERS_PER_HOUR,
        device_class=SensorDeviceClass.VOLUME_FLOW_RATE, state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
    ),
    *[
        ProxonSensorDescription(
            key=key, translation_key=tk, native_unit_of_measurement=UnitOfPower.WATT, device_class=SensorDeviceClass.POWER,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
        )
        for key, tk in (("WaermeleistungWaermepumpe", "heat_power_heat_pump"), ("WaermeleistungWaermetauscher", "heat_power_exchanger"))
    ],
    ProxonSensorDescription(
        key="AnteilWaermetauscher", translation_key="exchanger_share", native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
    ),
    *[
        ProxonSensorDescription(key=key, translation_key=tk, state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=1)
        for key, tk in (("COPWaermepumpe", "cop_heat_pump"), ("COPGesamt", "cop_total"), ("COPWaermepumpeHeute", "cop_heat_pump_today"))
    ],
    *[
        ProxonSensorDescription(
            key=key, translation_key=tk, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR, device_class=SensorDeviceClass.ENERGY,
            state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=1,
        )
        for key, tk in (("WaermeWaermepumpeHeute", "heat_today_heat_pump"), ("WaermeWaermetauscherHeute", "heat_today_exchanger"))
    ],
    ProxonSensorDescription(  # what a kWh of the heat pump's heat cost today (only with an electricity price)
        key="WaermepreisHeute", translation_key="heat_price_today", native_unit_of_measurement="ct/kWh",
        state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=1,
    ),
    # each room's heating panel today: its running time, and its energy when its power was entered (room devices)
    *[
        ProxonSensorDescription(
            key=f"NBE{i}HeizpanelLaufzeitHeute", translation_key="heating_panel_today", native_unit_of_measurement=UnitOfTime.HOURS,
            suggested_unit_of_measurement=UnitOfTime.MINUTES, device_class=SensorDeviceClass.DURATION,
            state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=0, room=i,
        )
        for i in range(ROOM_COUNT)
    ],
    *[
        ProxonSensorDescription(
            key=f"NBE{i}HeizpanelEnergieHeute", translation_key="heating_panel_energy_today",
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR, device_class=SensorDeviceClass.ENERGY,
            state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=2, room=i,
        )
        for i in range(ROOM_COUNT)
    ],
    ProxonSensorDescription(  # the compressor's energy while the unit defrosts
        key="AbtauenEnergieHeute", translation_key="energy_today_defrost", native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY, state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=2,
    ),
    *[
        ProxonSensorDescription(
            key=key, translation_key=tk, native_unit_of_measurement="K", suggested_display_precision=1,
            entity_category=EntityCategory.DIAGNOSTIC,
        )
        for key, tk in (("PTCEinschaltSchwelle", "ptc_on_threshold"), ("PTCAusschaltSchwelle", "ptc_off_threshold"))
    ],
    ProxonSensorDescription(
        key="FilterStandzeit", translation_key="filter_lifetime", native_unit_of_measurement=UnitOfTime.MONTHS,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    ProxonSensorDescription(
        key="UhrAbweichung", translation_key="clock_drift", native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
    ),
    _rpm("DrehzahlZuluft", "rpm_intake"),
    _rpm("DrehzahlAbluft", "rpm_exhaust"),
    _rpm("DrehzahlKompressor", "rpm_compressor"),
    ProxonSensorDescription(key="IstLuefterstufe", translation_key="actual_level", state_class=SensorStateClass.MEASUREMENT),
    ProxonSensorDescription(
        key="CurrentCO2", translation_key="co2", native_unit_of_measurement=PPM,
        device_class=SensorDeviceClass.CO2, state_class=SensorStateClass.MEASUREMENT,
    ),
    ProxonSensorDescription(
        key="LuftfeuchteRel", translation_key="humidity", native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.HUMIDITY, state_class=SensorStateClass.MEASUREMENT,
    ),
    ProxonSensorDescription(  # of the indoor air (extract air humidity and temperature), for the mould watch
        key="Taupunkt", translation_key="dew_point", native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=1,
    ),
    ProxonSensorDescription(
        key="IntensivlueftungsRestDauer", translation_key="boost_remaining", native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=SensorDeviceClass.DURATION,
    ),
    ProxonSensorDescription(
        key="FilterRestStunden", translation_key="filter_remaining", native_unit_of_measurement=UnitOfTime.HOURS,
        suggested_unit_of_measurement=UnitOfTime.DAYS, suggested_display_precision=0,
        device_class=SensorDeviceClass.DURATION,
    ),
    ProxonSensorDescription(
        key="LaufzeitFilter", translation_key="filter_runtime", native_unit_of_measurement=UnitOfTime.HOURS,
        device_class=SensorDeviceClass.DURATION, state_class=SensorStateClass.TOTAL_INCREASING, entity_category=EntityCategory.DIAGNOSTIC,
    ),
    ProxonSensorDescription(
        key="Betriebsstundenzaehler", translation_key="working_hours", native_unit_of_measurement=UnitOfTime.HOURS,
        device_class=SensorDeviceClass.DURATION, state_class=SensorStateClass.TOTAL_INCREASING, entity_category=EntityCategory.DIAGNOSTIC,
    ),
    ProxonSensorDescription(key="FirmwareVersion", translation_key="firmware", entity_category=EntityCategory.DIAGNOSTIC),
    ProxonSensorDescription(key="FirmwareT300", translation_key="firmware_t300", entity_category=EntityCategory.DIAGNOSTIC),
    ProxonSensorDescription(
        key="Kuehlbetrieb4Wegeventil", translation_key="valve", device_class=SensorDeviceClass.ENUM,
        options=["heating", "cooling"], entity_category=EntityCategory.DIAGNOSTIC,
    ),
]


# values come from the coordinator, nothing is fetched per entity
PARALLEL_UPDATES = 0


async def async_setup_entry(hass: HomeAssistant, entry: ProxonConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    data = coordinator.data or {}
    entities: list[SensorEntity] = []
    for d in SENSORS:
        # only what the unit actually reports (rooms, CO2 sensor, hot-water heat pump)
        # the icing is worked out from the defrost threshold, which is 0 while the fans stand: there whenever the unit has it
        # the days until the filter shutdown only while a change is due (unknown until then)
        if d.key not in data and not (d.key == "Vereisung" and "AbtauSchwelle" in data) and not (
                d.key == "FilterAbschaltungTage" and "LaufzeitFilter" in data):
            continue
        # no cooling hours on a unit that can only heat
        if d.key == "StundenKompressorKuehlen" and data.get("GeraeteTyp") == 0:
            continue
        # like the original app: a CO₂ reading of exactly 0 ppm means the unit has no CO₂ sensor
        if d.key == "CurrentCO2" and not data.get("CurrentCO2"):
            continue
        if d.key == "WaermepreisHeute" and not (entry.options.get(CONF_PRICE_SENSOR) or entry.options.get(CONF_FIXED_PRICE)):
            continue
        if d.room is not None and not room_connected(data, d.room):
            continue
        # the hot-water module's own values only when it is there (it answers 0 otherwise)
        if (d.key in ("FirmwareT300", "T300LuefterDrehzahl") or d.key.startswith(("T300Stunden", "WarmwasserKompressor", "Heizstab"))) \
                and "T300Betriebsart" not in data:
            continue
        entities.append(ProxonSensor(coordinator, d))
    # a room's heating panel energy: comes as soon as its power is entered (without a reload, which would rebuild the open page)
    panel_energy = {d.key: d for d in SENSORS if d.key.endswith("HeizpanelEnergieHeute")}
    shown = {e.entity_description.key for e in entities if isinstance(e, ProxonSensor)}

    @callback
    def add_panel_energy() -> None:
        values = coordinator.data or {}
        new = [d for k, d in panel_energy.items() if k not in shown and k in values and d.room is not None and room_connected(values, d.room)]
        if new:
            shown.update(d.key for d in new)
            async_add_entities([ProxonSensor(coordinator, d) for d in new])

    entry.async_on_unload(coordinator.async_add_listener(add_panel_energy))
    periods: dict[str, dict[str, ProxonEnergyPeriod]] = {}
    for key, power, tk in ENERGY:
        if power in data:
            total = ProxonEnergy(coordinator, key, power, tk)
            # the same energy for today / this week / this month / this year
            periods[key] = _periods(coordinator, total, tk)
            entities += [total, *periods[key].values()]
    # milestones (heat, CO₂, days, cold days, best COP, comfort, calm days)
    entities.append(ProxonMilestones(coordinator))
    # comfort per room and day, for the reviews
    if any(isinstance(data.get(f"NBE{n}Temperatur"), (int, float)) for n in range(ROOM_COUNT)):
        entities.append(ProxonComfort(coordinator))
    # the house check: heat loss per degree, heating limit, heat a year, a rough class with the living area
    if "T3Frischluft" in data:
        entities.append(ProxonHouse(coordinator))
    # the immersion heater's balance of this month (energy, hours, cost, how much the boost caused)
    if "T300RelaisHeizstab" in data:
        entities.append(ProxonHeaterMonth(coordinator))
    # the week ahead from the weather forecast and the unit's own days
    if "T3Frischluft" in data:
        entities.append(ProxonOutlook(coordinator))
    # what this month and year will probably come to: the whole unit (the year by the season)
    energy_year: ProxonForecast | None = None
    if whole := periods.get("EnergieGesamt"):
        energy_year = ProxonYearForecast(coordinator, whole["year"], "energy_total_forecast_year",
                                         compressor=periods.get("EnergieKompressor", {}).get("year"),
                                         ventilation=periods.get("EnergieLueftung", {}).get("year"))
        entities += [ProxonForecast(coordinator, whole["month"], "energy_total_forecast_month"), energy_year]
    if all(k in data for k in ("T3Frischluft", "T1Zuluft", "T7Abluft")):
        entities.append(ProxonHeatRecovery(coordinator))
    if "NBE0Temperatur" in data:
        entities.append(ProxonRoomAverage(coordinator))
    entities.append(ProxonLastWriteError(coordinator))
    # every room's heating element: not released / ready / heating
    entities += [ProxonHeatingElement(coordinator, i) for i in range(ROOM_COUNT) if room_connected(data, i) and element_state(data, i) is not None]
    # weekly ventilation schedule: one sensor per day, and the unit's clock (the schedule follows it)
    add_with_schedule(entry, coordinator, async_add_entities, lambda: [ProxonScheduleDay(coordinator, day) for day in range(7)])
    if unit_clock(data) is not None:
        entities.append(ProxonClock(coordinator))
    if coordinator.energy.supported:
        entities.append(ProxonEnergyStatus(coordinator))
    comfort = coordinator.comfort
    if comfort.cooling.supported:
        entities.append(ProxonFeatureStatus(coordinator, comfort.cooling, "NachtkuehlungStatus", "night_cooling_status",
                                            [C_OFF, C_IDLE, C_WAITING, C_COOLING, C_PROTECTING, C_NOT_SUMMER, C_BLOCKED]))
    if comfort.pvcool.supported:
        entities.append(ProxonFeatureStatus(coordinator, comfort.pvcool, "PVKuehlStatus", "pv_cooling_status",
                                            [CF.PV_OFF, CF.PV_IDLE, CF.PV_COOLING, CF.PV_ALREADY_ON, CF.PV_PAUSED, CF.PV_NOT_MODE,
                                             CF.PV_NO_SENSOR, CF.PV_BLOCKED]))
    if comfort.boost.supported:
        entities.append(ProxonFeatureStatus(coordinator, comfort.boost, "BoostStatus", "hot_water_boost_status",
                                            [B_OFF, B_IDLE, B_HEATING, B_ALREADY_ON, B_PAUSED, B_BLOCKED]))
    if coordinator.energy.legionella.supported:
        entities.append(ProxonFeatureStatus(coordinator, coordinator.energy.legionella, "LegionellenStatus", "legionella_status",
                                            [L.OFF, L.WAITING, L.LOOKING, L.STARTING, L.HEATING_SOLAR,
                                                                     L.HEATING_DUE, L.BLOCKED, L.PLANNED, L.HEATING_PLANNED]))
    # electricity cost: with a price sensor (dynamic tariff) or a fixed price
    if (entry.options.get(CONF_PRICE_SENSOR) or entry.options.get(CONF_FIXED_PRICE)) and "LeistungGesamt" in data:
        cost = ProxonEnergyCost(coordinator, hass.config.currency)
        cost_periods = _periods(coordinator, cost, "energy_cost")
        entities += [cost, *cost_periods.values(), ProxonForecast(coordinator, cost_periods["month"], "energy_cost_forecast_month")]
        if energy_year is not None:
            entities.append(ProxonYearForecast(coordinator, cost_periods["year"], "energy_cost_forecast_year", energy=energy_year))
    if comfort.season.supported:
        entities.append(ProxonFeatureStatus(coordinator, comfort.season, "SaisonStatus", "season_status",
                                            [S_OFF, S_COLLECTING, S_SUMMER, S_WINTER, S_MANUAL, S_BLOCKED]))
    if "Antwortzeit" in data:
        entities += [ProxonResponseTime(coordinator), ProxonConnectionPath(coordinator)]
    if coordinator.link_counts is not None:
        entities.append(ProxonLinkQuality(coordinator))
    else:  # no longer in the home network: its entity goes
        reg = er.async_get(hass)
        if old := reg.async_get_entity_id("sensor", DOMAIN, f"{base_id(coordinator)}_{LINK_KEY}"):
            reg.async_remove(old)
    entities.append(ProxonLastReading(coordinator))
    entities.append(ProxonLastChange(coordinator))
    entities.append(ProxonSettingsSaved(coordinator))
    entities.append(ProxonQuickAction(coordinator))
    entities.append(ProxonTrial(coordinator))
    entities += [ProxonWhy(coordinator, key, tk, why, options) for key, tk, why, options in (
        ("WarumLueftung", "why_ventilation", WHY.fan, WHY.FAN_REASONS),
        ("WarumWarmwasser", "why_hot_water", WHY.water, WHY.WATER_REASONS),
        ("WarumKuehlung", "why_cooling", WHY.cooling, WHY.COOLING_REASONS),
    ) if why(coordinator) is not None]
    if "LaufzeitFilter" in data:
        entities.append(ProxonFilterChanged(coordinator))
    if "T300RelaisKompressor" in data and "WarmwasserIstTemperatur" in data:
        entities += [ProxonWaterFullAt(coordinator), ProxonWaterCharge(coordinator)]
    if "DrehzahlKompressor" in data and "T3Frischluft" in data:
        entities.append(ProxonRunLength(coordinator))
    # when each room below its target will be warm (room devices)
    def warm_at(values: dict, i: int) -> list:
        return [ProxonRoomWarmAt(coordinator, i)] if isinstance(values.get(f"NBE{i}Temperatur"), (int, float)) else []

    warm = {i for i in range(ROOM_COUNT) if (i == 0 or room_connected(data, i)) and warm_at(data, i)}
    entities += [ProxonRoomWarmAt(coordinator, i) for i in sorted(warm)]
    watch_new_rooms(entry, coordinator, async_add_entities, warm_at, set(warm))
    async_add_entities(entities)

    # a room connected later: its temperature and heating element at the next reading
    def room_entities(values: dict, i: int) -> list:
        out: list[SensorEntity] = [ProxonSensor(coordinator, d) for d in SENSORS if d.room == i and d.key in values]
        if element_state(values, i) is not None:
            out.append(ProxonHeatingElement(coordinator, i))
        return out

    watch_new_rooms(entry, coordinator, async_add_entities, room_entities, {i for i in range(ROOM_COUNT) if room_connected(data, i)})


class ProxonSensor(ProxonEntity, SensorEntity):
    entity_description: ProxonSensorDescription
    # the COP curve's days: shown by the page, not kept in the recorder's history with every change
    _unrecorded_attributes = frozenset({"days", "today"})

    def __init__(self, coordinator, description: ProxonSensorDescription) -> None:
        device = room_device(coordinator, description.room) if description.room is not None else None
        super().__init__(coordinator, description.key, description.translation_key or description.key, device=device)
        self.entity_description = description

    @property
    def available(self) -> bool:
        # the days until the filter shutdown: unknown (not unavailable) while no change is due
        if self._key == "FilterAbschaltungTage":
            return self.coordinator.last_update_success and "LaufzeitFilter" in (self.coordinator.data or {})
        # today's COP carries the days (COP curve, months, defrosts, year in review): unknown, not unavailable, until the
        # compressor has run a while today - unavailable would drop the days with it
        if self._key == "COPWaermepumpeHeute":
            return self.coordinator.last_update_success
        return super().available

    @property
    def native_value(self):
        v = self.raw_value
        if v is None:
            return None
        if self._key == "Kuehlbetrieb4Wegeventil":
            return "cooling" if v else "heating"
        if self._key == "AktuellerBetrieb":
            return OPERATION_KEYS.get(int(v))
        if self._key == "GeraeteTyp":
            return {0: "heating_only", 1: "heating_cooling"}.get(int(v))
        if self._key in ("FirmwareVersion", "FirmwareT300", "IstLuefterstufe", "IntensivlueftungsRestDauer", "UhrAbweichung",
                         "FilterStandzeit", "WarmwasserLadezustand", "WarmwasserDuschminuten") or self._key.endswith("StartsHeute"):
            return int(v)
        return v

    @property
    def extra_state_attributes(self) -> dict | None:
        data = self.coordinator.data or {}
        if self._key == "FilterRestStunden":
            return {"filter_lifetime_months": filter_months(data)}
        if self._key == "T300Verdampfer":  # below this the T300 defrosts (its own setting): only longer below is worth a notice
            return {"defrost_below": data.get("T300AbtauGrenze")}
        if self._key == "WarmwasserDuschminuten":  # the litres warmer than the shower (an estimate)
            return {"hot_liters": data.get("WarmwasserHeissLiter")}
        if self._key == "COPWaermepumpeHeute":  # the COP curve: one point per day (outdoor average, COP), and today so far
            heat = self.coordinator.heat
            return {"yesterday": data.get("COPWaermepumpeGestern"), "days": heat.days, "today": heat.day_point()}
        if self._key == "WaermepreisHeute":
            return {"yesterday": data.get("WaermepreisGestern"), "compare": self.coordinator.heat_compare_price}
        if self._key == "LuftmengeAktuell":  # entered from the commissioning report, or the estimate
            level = data.get("IstLuefterstufe")
            return {"level": int(level) if isinstance(level, (int, float)) else None,
                    "estimated": not (isinstance(level, (int, float)) and self.coordinator.airflow_entered(int(level)))}
        if self._key == "AbtauenLaufzeitHeute":  # how long one defrost takes on average (minutes), today and yesterday
            return {"yesterday": data.get("AbtauenLaufzeitGestern"),
                    "average_minutes": _average_minutes(data.get("AbtauenLaufzeitHeute"), data.get("AbtauenStartsHeute")),
                    "average_minutes_yesterday": _average_minutes(data.get("AbtauenLaufzeitGestern"), data.get("AbtauenStartsGestern"))}
        if self._key.endswith("Heute"):
            return {"yesterday": data.get(self._key.removesuffix("Heute") + "Gestern")}
        return None


# energy counters for the Energy dashboard: (key, power value they add up, translation key)
ENERGY = [("EnergieGesamt", "LeistungGesamt", "energy_total"), ("EnergieKompressor", "LeistungKompressor", "energy_compressor"),
          ("EnergieLueftung", "LeistungLueftung", "energy_ventilation"),
          # the hot-water module, estimated (not part of the unit's total, which the unit measures)
          ("EnergieWarmwasserWP", "LeistungWarmwasserWP", "energy_hot_water_pump"), ("EnergieHeizstab", "LeistungHeizstab", "energy_immersion_heater")]
# the estimated hot-water counters start with what already ran today (its running time today x rated power): the power key
# and the running time (hours today) it is taken from
TODAY_FROM_RUNTIME = {"LeistungWarmwasserWP": "WarmwasserKompressorLaufzeitHeute", "LeistungHeizstab": "HeizstabLaufzeitHeute"}
# a gap between two readings longer than this (or three query intervals; Home Assistant stopped, unit not reachable) isn't counted
MAX_GAP_SECONDS = 15 * 60


class ProxonEnergy(ProxonEntity, RestoreSensor):
    """Energy the unit used (kWh), added up from its power readings (trapezoidal rule). Kept across restarts; for the
    Energy dashboard (individual devices)."""

    _attr_native_unit_of_measurement: str | None = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator, key: str, power_key: str, tk: str) -> None:
        super().__init__(coordinator, key, tk)
        self._power_key = power_key
        self._kwh = 0.0
        self._last: tuple[float, float] | None = None  # (watt, monotonic time)
        self.restored = False  # the total from before a restart is back (the period sensors count from it)
        self.taken_over: tuple[str, float] | None = None  # (day, kWh) taken over from today's running time at the start

    @property
    def available(self) -> bool:
        return True

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_sensor_data()) is not None and isinstance(last.native_value, (int, float)):
            self._kwh = float(last.native_value)
        self._take_over_today()
        self.restored = True
        self._add(time.monotonic())

    def _take_over_today(self) -> None:
        """An estimated hot-water counter that has counted nothing yet (new, or installed after the module ran today) starts
        with what ran today before: the running time today x the rated power. Earlier days aren't known."""
        runtime_key = TODAY_FROM_RUNTIME.get(self._power_key)
        if runtime_key is None or self._kwh > 0:
            return
        hours = (self.coordinator.data or {}).get(runtime_key)
        if isinstance(hours, (int, float)) and hours > 0:
            self._kwh = round(hours * self.coordinator.water_rated_power()[self._power_key] / 1000, 4)
            self.taken_over = (dt_util.now().date().isoformat(), self._kwh)

    def _add(self, now: float) -> None:
        watt = (self.coordinator.data or {}).get(self._power_key)
        if not isinstance(watt, (int, float)) or not self.coordinator.last_update_success:
            self._last = None
            return
        interval = self.coordinator.update_interval.total_seconds() if self.coordinator.update_interval else 0
        if self._last is not None and 0 < now - self._last[1] <= max(MAX_GAP_SECONDS, 3 * interval):
            self._kwh += self._count((self._last[0] + watt) / 2 * (now - self._last[1]) / 3_600_000)
        self._last = (float(watt), now)

    @callback
    def _handle_coordinator_update(self) -> None:
        self._add(time.monotonic())
        super()._handle_coordinator_update()

    def _count(self, kwh: float) -> float:
        """What a piece of energy adds to the total."""
        return kwh

    @property
    def native_value(self) -> float:
        return round(self._kwh, 4)


# energy per period: (key suffix, period)
PERIODS = (("Heute", "day"), ("Woche", "week"), ("Monat", "month"), ("Jahr", "year"))


def _average_minutes(hours, count) -> float | None:
    """Minutes per run: the running time (hours) shared out over the runs."""
    if not isinstance(hours, (int, float)) or not isinstance(count, (int, float)) or count <= 0:
        return None
    return round(hours * 60 / count, 1)


def _periods(coordinator, total: ProxonEnergy, tk: str) -> dict[str, ProxonEnergyPeriod]:
    """The total for today / this week / this month / this year."""
    return {period: ProxonEnergyPeriod(coordinator, total, suffix, f"{tk}_{period}", period) for suffix, period in PERIODS}


def period_of(now: datetime, period: str) -> str:
    """Which day / week (ISO, starting on Monday) / month / year a local time belongs to."""
    if period == "day":
        return now.date().isoformat()
    if period == "week":
        year, week, _ = now.isocalendar()
        return f"{year}-W{week:02d}"
    if period == "month":
        return f"{now.year}-{now.month:02d}"
    return str(now.year)


def period_bounds(now: datetime, period: str) -> tuple[datetime, datetime]:
    """Start and end (local time) of the day / week / month / year a local time belongs to."""
    day = now.date()
    if period == "day":
        first, after = day, day + timedelta(days=1)
    elif period == "week":
        first = day - timedelta(days=day.weekday())
        after = first + timedelta(days=7)
    elif period == "month":
        first = day.replace(day=1)
        after = (first + timedelta(days=32)).replace(day=1)
    else:
        first, after = day.replace(month=1, day=1), day.replace(year=day.year + 1, month=1, day=1)
    return dt_util.start_of_local_day(first), dt_util.start_of_local_day(after)


class ProxonEnergyPeriod(ProxonEntity, RestoreSensor):
    """Energy used (or what it cost) today / this week / this month / this year: the running total minus its value at the
    start of the period (local time). Starts again from 0 with every new period; kept across restarts."""

    _attr_suggested_display_precision = 2

    def __init__(self, coordinator, total: ProxonEnergy, suffix: str, tk: str, period: str) -> None:
        super().__init__(coordinator, f"{total._key}{suffix}", tk)
        self._total = total
        self._period = period
        self._current: str | None = None  # the period counted now
        self._start: float | None = None  # the total at its start
        self.counting_since: datetime | None = None  # the period's start, or later when counting began within it
        self._attr_native_unit_of_measurement = total.native_unit_of_measurement
        self._attr_device_class = total.device_class
        # money is a "total" with a reset time; energy simply starts again from 0
        self._attr_state_class = SensorStateClass.TOTAL if total.device_class == SensorDeviceClass.MONETARY \
            else SensorStateClass.TOTAL_INCREASING

    @property
    def available(self) -> bool:
        return True

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (state := await self.async_get_last_state()) is not None:
            a = state.attributes
            start = a.get("period_start_value", a.get("period_start_kwh"))
            if isinstance(a.get("period"), str) and isinstance(start, (int, float)):
                self._current, self._start = a["period"], float(start)
                since = a.get("counting_since")
                self.counting_since = dt_util.parse_datetime(since) if isinstance(since, str) else None

    @property
    def last_reset(self) -> datetime | None:
        if self._attr_state_class != SensorStateClass.TOTAL:
            return None
        return period_bounds(dt_util.now(), self._period)[0]

    @property
    def native_value(self) -> float | None:
        if not self._total.restored:  # the total isn't back yet after a restart: nothing to count from
            return None
        total = self._total._kwh
        now = dt_util.now()
        current = period_of(now, self._period)
        if self._current != current or self._start is None or self._start > total:
            start_of_period = period_bounds(now, self._period)[0]
            # counted right through the change of period: this one is counted from its start; otherwise (first time,
            # Home Assistant off at the change, total started again) only from now
            through = self._current is not None and self._current == period_of(start_of_period - timedelta(seconds=1), self._period)
            self.counting_since = start_of_period if through and self._start is not None and self._start <= total else now
            first, taken = self._current is None, self._total.taken_over
            self._current, self._start = current, total
            if first and taken is not None and taken[0] == now.date().isoformat():
                # the total started with what ran today: that belongs to this period too, counted since today's start
                self._start = total - taken[1]
                self.counting_since = max(start_of_period, dt_util.start_of_local_day(now))
        if self.counting_since is None:
            self.counting_since = now
        return round(total - self._start, 4)

    @property
    def extra_state_attributes(self) -> dict:
        return {"period": self._current, "period_start_value": None if self._start is None else round(self._start, 4),
                "counting_since": self.counting_since.isoformat() if self.counting_since else None}


# a forecast needs this much counted time first, so a single unusual hour doesn't decide it
FORECAST_MIN = {"month": timedelta(hours=12), "year": timedelta(days=3)}


class ProxonForecast(ProxonEntity, SensorEntity):
    """What this month / this year will probably come to: what has been counted so far, extended at the same rate to the
    whole period. Only an estimate - the weather of the rest of the period decides."""

    _attr_suggested_display_precision = 0

    def __init__(self, coordinator, so_far: ProxonEnergyPeriod, tk: str) -> None:
        super().__init__(coordinator, f"{so_far._key}Prognose", tk)
        self._so_far = so_far
        self._attr_native_unit_of_measurement = so_far.native_unit_of_measurement
        self._attr_device_class = so_far.device_class

    @property
    def available(self) -> bool:
        return True

    def _counted(self) -> tuple[float, timedelta] | None:
        value, since = self._so_far.native_value, self._so_far.counting_since
        if value is None or since is None:
            return None
        return float(value), dt_util.now() - since

    @property
    def native_value(self) -> float | None:
        counted = self._counted()
        if counted is None or counted[1] < FORECAST_MIN[self._so_far._period]:
            return None
        value, duration = counted
        start, end = period_bounds(dt_util.now(), self._so_far._period)
        return round(value * (end - start).total_seconds() / duration.total_seconds(), 2)

    @property
    def extra_state_attributes(self) -> dict:
        counted = self._counted()
        return {"so_far": None if counted is None else round(counted[0], 2),
                "counted_days": None if counted is None else round(counted[1].total_seconds() / 86400, 1)}


# Share of a year's heating in each month (January .. December): heating degree days of a German average year. The
# compressor heats mostly in winter; ventilation and electronics need about the same all year round.
HEATING_SHARE = (0.175, 0.15, 0.13, 0.085, 0.04, 0.01, 0.005, 0.005, 0.025, 0.075, 0.125, 0.175)


def heating_weight(start: datetime, end: datetime) -> float:
    """Which share of a year's heating falls between two times (month by month, each month by the part of it covered)."""
    total, cursor = 0.0, start
    while cursor < end:
        month_start, month_end = period_bounds(cursor, "month")
        part_end = min(end, month_end)
        total += HEATING_SHARE[cursor.month - 1] * (part_end - cursor).total_seconds() / (month_end - month_start).total_seconds()
        cursor = part_end
    return total


class ProxonYearForecast(ProxonForecast):
    """What this year will probably come to, by the season: ventilation and electronics at the rate counted so far, the
    compressor weighted by the typical heating of each month (a few counted days in November don't make a whole year of
    November). The cost: that energy at the average price counted so far. Without the split into compressor and
    ventilation the whole consumption is weighted by the season."""

    def __init__(self, coordinator, so_far: ProxonEnergyPeriod, tk: str, compressor: ProxonEnergyPeriod | None = None,
                 ventilation: ProxonEnergyPeriod | None = None, energy: ProxonForecast | None = None) -> None:
        super().__init__(coordinator, so_far, tk)
        self._compressor, self._ventilation, self._energy = compressor, ventilation, energy

    @staticmethod
    def _part(period: ProxonEnergyPeriod | None, now: datetime) -> tuple[float, datetime] | None:
        if period is None or period.counting_since is None or (value := period.native_value) is None:
            return None
        return float(value), period.counting_since

    def _energy_year(self, now: datetime) -> float | None:
        """The whole year's energy: seasonal compressor plus steady ventilation, or the total weighted by the season."""
        start, end = period_bounds(now, "year")
        year = (end - start).total_seconds()
        comp, vent = self._part(self._compressor, now), self._part(self._ventilation, now)
        if comp is not None and vent is not None:
            weight = heating_weight(comp[1], now)
            counted = (now - vent[1]).total_seconds()
            if weight <= 0 or counted <= 0:
                return None
            return comp[0] / weight + vent[0] * year / counted
        total = self._part(self._so_far, now)
        if total is None or (weight := heating_weight(total[1], now)) <= 0:
            return None
        return total[0] / weight

    @property
    def native_value(self) -> float | None:
        counted = self._counted()
        if counted is None or counted[1] < FORECAST_MIN["year"]:
            return None
        now = dt_util.now()
        if self._energy is None:  # energy
            value = self._energy_year(now)
            return None if value is None else round(value, 2)
        # cost: the year's energy at the average price counted so far
        energy_year = self._energy.native_value
        energy = self._part(self._energy._so_far, now)
        cost = self._part(self._so_far, now)
        if energy_year is None or energy is None or cost is None or energy[0] <= 0:
            return None
        if abs((cost[1] - energy[1]).total_seconds()) > 3600:  # the price came later: energy since then isn't known
            price = self.coordinator.energy.price_ct()
            return None if price is None else round(energy_year * price / 100, 2)
        return round(energy_year * cost[0] / energy[0], 2)

    @property
    def extra_state_attributes(self) -> dict:
        return {**super().extra_state_attributes, "method": "seasonal"}


class ProxonEnergyCost(ProxonEnergy):
    """What the unit's electricity cost (in the currency of Home Assistant), added up from its power and the price sensor
    chosen in the options. A piece of energy is counted at the price of that moment; without a price it costs nothing."""

    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL

    def __init__(self, coordinator, currency: str) -> None:
        super().__init__(coordinator, "Stromkosten", "LeistungGesamt", "energy_cost")
        self._attr_native_unit_of_measurement = currency

    def _count(self, kwh: float) -> float:
        price_ct = self.coordinator.energy.price_ct()
        return 0.0 if price_ct is None else kwh * price_ct / 100


class ProxonHeatingElement(ProxonEntity, SensorEntity):
    """The room's electric heating element: not released, ready (released, no heat needed) or heating (released and the room
    too cold, as the Proxon app shows it)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["off", "ready", "heating"]

    def __init__(self, coordinator, room: int) -> None:
        super().__init__(coordinator, f"NBE{room}Waermeelement", "heating_element", device=room_device(coordinator, room))
        self._room = room

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and element_state(self.coordinator.data or {}, self._room) is not None

    @property
    def native_value(self) -> str | None:
        return element_state(self.coordinator.data or {}, self._room)

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        temp, target = data.get(f"NBE{self._room}Temperatur"), room_target(data, self._room)
        below = round(target - temp, 1) if isinstance(temp, (int, float)) and isinstance(target, (int, float)) else None
        # "thresholds": as the unit decides (its switch-on/off thresholds), "panel": by the room panel's LED level
        return {"below_target": below, "decided_by": "thresholds" if ptc_thresholds(data) else "panel"}


class ProxonHeatRecovery(ProxonEntity, RestoreSensor):
    """Efficiency of the heat exchanger (%), from outdoor, supply and extract air. Only measurable while the heat pump is off,
    the bypass closed and outdoor and extract air at least 5 K apart; in between the last measured value is kept."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Waermerueckgewinnung", "heat_recovery")
        self._last: float | None = None
        self._measured_at: datetime | None = None

    async def async_added_to_hass(self) -> None:
        """Take over the last measurement from before a restart: while the heat pump runs (most of the winter) nothing
        can be measured, and the sensor would stay empty until it pauses."""
        await super().async_added_to_hass()
        if self._last is not None:
            return
        if (last := await self.async_get_last_sensor_data()) is not None and isinstance(last.native_value, (int, float)):
            self._last = float(last.native_value)
            state = await self.async_get_last_state()
            when = state.attributes.get("measured_at") if state else None
            self._measured_at = dt_util.parse_datetime(when) if isinstance(when, str) else None
            self.async_write_ha_state()

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def native_value(self) -> float | None:
        value = heat_recovery(self.coordinator.data or {})
        if value is not None:
            if value != self._last or self._measured_at is None:
                self._measured_at = dt_util.utcnow()
            self._last = value
        return None if self._last is None else int(self._last)

    @property
    def extra_state_attributes(self) -> dict:
        return {"measuring_now": heat_recovery(self.coordinator.data or {}) is not None, "measured_at": self._measured_at}


class ProxonRoomAverage(ProxonEntity, SensorEntity):
    """Mean temperature of all rooms with a panel (the indoor temperature on the dashboard's start page)."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "RaumMittel", "rooms_average")

    def _temperatures(self) -> list[float]:
        data = self.coordinator.data or {}
        out = []
        for i in range(ROOM_COUNT):
            value = data.get(f"NBE{i}Temperatur")
            if room_connected(data, i) and isinstance(value, (int, float)):
                out.append(float(value))
        return out

    @property
    def raw_value(self) -> float | None:
        temps = self._temperatures()
        return round(sum(temps) / len(temps), 2) if temps else None

    @property
    def native_value(self) -> float | None:
        return self.raw_value

    @property
    def extra_state_attributes(self) -> dict:
        return {"rooms": len(self._temperatures())}


class ProxonLastWriteError(ProxonEntity, SensorEntity):
    """When the unit last refused or didn't take a change, which value, and why (fault, not taken over, no connection)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["none", "not_accepted", "fault", "no_connection"]
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "LetzterSchreibfehler", "last_write_error")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> str:
        err = self.coordinator.last_write_error
        return "none" if err is None else err["reason"]

    @property
    def extra_state_attributes(self) -> dict:
        err = self.coordinator.last_write_error or {}
        return {"time": err.get("time"), "value": err.get("name"), "wanted": err.get("wanted"), "got": err.get("got"),
                "count": self.coordinator.write_errors}


class ProxonScheduleDay(ProxonEntity, SensorEntity):
    """One day of the weekly ventilation schedule in one line; the three phases as attributes."""


    def __init__(self, coordinator, day: int) -> None:
        super().__init__(coordinator, f"Zeitprogramm{day}", f"schedule_{DAYS[day]}")
        self._day = day

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and read_day(self.coordinator.data or {}, self._day) is not None

    @property
    def native_value(self) -> str | None:
        phases = read_day(self.coordinator.data or {}, self._day)
        if phases is None:
            return None
        german = (self.hass.config.language or "").startswith("de") if self.hass else False
        return summary(phases, "Stufe" if german else "level", "Aus" if german else "Off")

    @property
    def extra_state_attributes(self) -> dict:
        phases = read_day(self.coordinator.data or {}, self._day) or []
        return {
            f"phase_{i + 1}": {"start": hhmm(p.start), "end": hhmm(p.end), "level": p.level, "active": p.active}
            for i, p in enumerate(phases)
        }


class _Moving:
    """A time that moves on with every reading. Home Assistant's "Activity" leaves out sensors that have a state class, whatever
    it says; an empty one keeps these times out of it and makes them no number (no statistics, no curve)."""

    @property
    def capability_attributes(self) -> dict[str, Any]:
        return {ATTR_STATE_CLASS: ""}


class ProxonClock(_Moving, ProxonEntity, SensorEntity):
    """The unit's own clock. The weekly schedule runs on it, so a wrong clock shifts the schedule."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "UhrMinute", "unit_clock")
        self._attr_unique_id = f"{(self._attr_unique_id or '').removesuffix('_UhrMinute')}_Uhr"

    @property
    def native_value(self):
        clock = unit_clock(self.coordinator.data or {})
        return None if clock is None else clock.replace(tzinfo=dt_util.get_default_time_zone())


# rough limits for guessing the connection path from the response time (Nabto doesn't report the path for these queries)
LOCAL_MS = 15
DIRECT_MS = 60


def connection_path(ms: float) -> str:
    if ms < LOCAL_MS:
        return "local"
    if ms < DIRECT_MS:
        return "internet"
    return "relay"


class ProxonResponseTime(ProxonEntity, SensorEntity):
    """How quickly the unit answers (the quickest query of the last read)."""

    _attr_native_unit_of_measurement = UnitOfTime.MILLISECONDS
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Antwortzeit", "response_time")

    @property
    def native_value(self):
        return self.raw_value


class ProxonConnectionPath(ProxonEntity, SensorEntity):
    """The way the data takes: home network, directly over the internet, or through Nabto's relay server.
    Exact for the integration's own home network connection; through the Proxon server estimated from the response time,
    because the Nabto library doesn't tell it."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["local", "internet", "relay", "demo"]
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Antwortzeit", "connection_path")
        self._attr_unique_id = f"{self._attr_unique_id}_path"

    @property
    def _direct(self) -> bool:
        return (self.coordinator.data or {}).get(PATH_KEY) == "local"

    @property
    def native_value(self) -> str | None:
        if (self.coordinator.data or {}).get(PATH_KEY) == "demo":  # the simulated unit
            return "demo"
        if self._direct:
            return "local"
        return None if self.raw_value is None else connection_path(float(self.raw_value))

    @property
    def extra_state_attributes(self) -> dict:
        attrs = {"response_time_ms": self.raw_value, "estimated": not self._direct}
        if via := (self.coordinator.data or {}).get(PATH_KEY):
            attrs["via"] = via  # "local": the integration's home network connection, "cloud": through the Proxon server
        return attrs


class ProxonEnergyStatus(ProxonEnergyEntity, SensorEntity):
    """What the hot-water energy manager is doing, and why (surplus, price, starts today as attributes)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [OFF, WAITING, STARTING, HEATING_SOLAR, HEATING_PRICE, PAUSED, BLOCKED, NO_SOURCE]

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Energiemanager", "energy_status")

    @property
    def native_value(self) -> str:
        return self.manager.status

    @property
    def extra_state_attributes(self) -> dict:
        d = self.manager.details
        st = self.manager.state
        return {
            "surplus_w": d.get("surplus_w"),
            "price_ct_kwh": None if d.get("price_ct") is None else round(d["price_ct"], 2),
            "starts_today": st.starts,
            "heating_since": st.since.isoformat() if st.since else None,
            "previous_target": st.saved_target,
        }


class ProxonFeatureStatus(ProxonEnergyEntity, SensorEntity):
    """What summer night cooling / hot-water boost is doing; the values it decided on as attributes."""

    _attr_device_class = SensorDeviceClass.ENUM

    def __init__(self, coordinator, feature, key: str, tk: str, options: list[str]) -> None:
        super().__init__(coordinator, key, tk, feature)
        self._attr_options = options

    @property
    def native_value(self) -> str:
        return self.manager.status

    @property
    def extra_state_attributes(self) -> dict:
        attrs = dict(self.manager.details)
        saved = getattr(self.manager.state, "saved_level", None)
        if saved is not None:
            attrs["previous_level"] = saved
        return attrs


LINK_KEY = "HeimnetzWiederholt"


class ProxonLinkQuality(ProxonEntity, SensorEntity):
    """Requests in the home network that had to be sent again in the last 24 hours (%), because an answer got lost (link_quality.py)."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 1
    _unrecorded_attributes = frozenset({"requests", "sent_again", "failed"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, LINK_KEY, "link_quality")

    @property
    def available(self) -> bool:
        return True  # most of all while readings fail

    @property
    def native_value(self) -> float | None:
        return self.coordinator.link.share

    @property
    def extra_state_attributes(self) -> dict:
        link = self.coordinator.link
        return {"level": link.level, "requests": link.requests, "sent_again": link.resent, "failed": link.failed}


class ProxonLastReading(_Moving, ProxonEntity, SensorEntity):
    """When the unit last answered a full reading. Stays at that time while readings fail - so an automation can tell
    "Proxon hasn't answered for 30 minutes" (e.g. a template or a time pattern comparing it with now)."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "LetzteAbfrage", "last_reading")

    @property
    def available(self) -> bool:
        return self.coordinator.last_success is not None

    @property
    def native_value(self):
        return self.coordinator.last_success


class ProxonLastChange(ProxonEntity, SensorEntity):
    """When a setting of the unit last changed, and (attribute `history`, newest first) who changed what: Home Assistant
    ("ha") or somebody else at the room panels, the control panel or the Proxon app ("other"). For the page's review."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"history", "history_since"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "LetzteAenderung", "last_change")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def native_value(self):
        events = self.coordinator.change_log.events
        return dt_util.parse_datetime(events[-1]["t"]) if events else None

    @property
    def extra_state_attributes(self) -> dict:
        log = self.coordinator.change_log
        return {"history": list(reversed(log.events)), "history_since": log.since}


class ProxonQuickAction(ProxonEntity, SensorEntity):
    """The quick action running now (its name; unknown while none runs), until when, and (attribute `actions`) all of them
    for the page (quick.py)."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"actions"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Schnellaktion", "quick_action")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and getattr(self.coordinator, "quick", None) is not None

    @property
    def native_value(self):
        run = self.coordinator.quick.running
        return run["name"] if run else None

    @property
    def extra_state_attributes(self) -> dict:
        q = self.coordinator.quick
        run = q.running
        return {"actions": [{**a, "steps": [dict(s) for s in a["steps"]]} for a in q.actions],
                "index": q.index_of(q.running_id) if run else None, "until": run.get("until") if run else None}


class ProxonTrial(ProxonEntity, SensorEntity):
    """The savings test (trial.py): whether one runs; its plan, points and result as attributes for the page."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_options = TRIAL_STATES
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Sparversuch", "savings_test")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and getattr(self.coordinator, "trial", None) is not None

    @property
    def native_value(self) -> str:
        return self.coordinator.trial.status

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.trial.attributes()


class ProxonWhy(ProxonEntity, SensorEntity):
    """Why the ventilation level / the hot-water target / the cooling is as it is now: the automation at work, the unit itself,
    or who set it last; the details as attributes (why.py)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(self, coordinator, key: str, tk: str, why: Callable[[Any], WHY.Why | None], reasons: list[str]) -> None:
        super().__init__(coordinator, key, tk)
        self._why = why
        self._attr_options = reasons

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self._why(self.coordinator) is not None

    @property
    def native_value(self) -> str | None:
        why = self._why(self.coordinator)
        return why["reason"] if why else None

    @property
    def extra_state_attributes(self) -> dict:
        return {k: v for k, v in (self._why(self.coordinator) or {}).items() if k != "reason" and v is not None}


class ProxonSettingsSaved(ProxonEntity, SensorEntity):
    """When the unit's settings were last saved (settings_backup.py), and (attribute `snapshots`, newest first) each snapshot
    with what putting it back would change now. For the page; actions save_settings / restore_settings."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"snapshots"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "EinstellungenGesichert", "settings_saved")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and getattr(self.coordinator, "settings_backup", None) is not None

    @property
    def native_value(self):
        snaps = self.coordinator.settings_backup.snapshots
        return dt_util.parse_datetime(snaps[-1]["t"]) if snaps else None

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        return {"snapshots": [{"time": s["t"], "kind": s.get("kind"), "changes": diff(s, data)}
                              for s in reversed(self.coordinator.settings_backup.snapshots)]}


FILTER_RESET_HOURS = 24  # the filter's running hours dropping by more than this: the filter was changed (reset at the unit)


class ProxonFilterChanged(ProxonEntity, RestoreSensor):
    """When the filters were last changed. The unit doesn't say; its filter running hours start again from 0 when the change
    is confirmed at its panel, so a drop of them is the change. Until one is seen, estimated from the running hours (the unit
    runs around the clock), marked as estimated. Kept across restarts."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _unrecorded_attributes = frozenset({"history"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "FilterGewechselt", "filter_changed")
        self._changed: datetime | None = None
        self._estimated = True
        self._prev: float | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and (when := dt_util.parse_datetime(last.state)) is not None:
            self._changed, self._estimated = when, bool(last.attributes.get("estimated", True))
        self._follow()

    @callback
    def _handle_coordinator_update(self) -> None:
        self._follow()
        super()._handle_coordinator_update()

    def _follow(self) -> None:
        hours = (self.coordinator.data or {}).get("LaufzeitFilter")
        if not isinstance(hours, (int, float)):
            return
        now = dt_util.utcnow()
        if self._prev is not None and hours < self._prev - FILTER_RESET_HOURS:  # the running hours started again: changed now
            self._changed, self._estimated = now, False
        elif self._changed is None or (self._estimated and abs((now - timedelta(hours=float(hours)) - self._changed).total_seconds()) > 86400):
            self._changed, self._estimated = now - timedelta(hours=float(hours)), True  # not seen yet: from the running hours
        self._prev = float(hours)

    @property
    def available(self) -> bool:
        return self._changed is not None

    @property
    def native_value(self):
        return self._changed

    @property
    def extra_state_attributes(self) -> dict:
        # every change seen (newest first): when, and after how many running hours of that filter
        return {"estimated": self._estimated, "history": list(reversed(self.coordinator.filter_log.events))}


class ProxonWaterCharge(ProxonEntity, SensorEntity):
    """When the hot-water tank was last heated up; every charge (newest first), the one running now and how fast the heat pump
    warms the tank as attributes (water_log.py). The electricity is estimated from the rated powers."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"history", "history_since", "running"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "LetzteWarmwasserLadung", "last_water_charge")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def native_value(self):
        events = self.coordinator.water_log.events
        return dt_util.parse_datetime(events[-1]["end"]) if events else None

    @property
    def extra_state_attributes(self) -> dict:
        log = self.coordinator.water_log
        return {"history": list(reversed(log.events)), "history_since": log.since, "running": log.running(), "speed": log.speed()}


class ProxonRunLength(ProxonEntity, SensorEntity):
    """How long the heat pump runs per start (average of the last 7 days); how it runs by outdoor temperature as attributes
    (run_profile.py)."""

    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 1
    _unrecorded_attributes = frozenset({"classes"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "KompressorLaufJeStart", "run_length")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def native_value(self) -> float | None:
        return self.coordinator.run_profile.run_hours()

    @property
    def extra_state_attributes(self) -> dict:
        profile = self.coordinator.run_profile
        return {"classes": profile.classes(), **profile.summary(), "days": len(profile.days)}


class ProxonWaterFullAt(_Moving, ProxonEntity, SensorEntity):
    """When the hot water is probably full: while the heat pump or the immersion heater heats it, from how fast the middle
    temperature rises (after some minutes of heating). Empty while it isn't heated."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "WarmwasserVollUm", "hot_water_full_at")

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def native_value(self):
        return (self.coordinator.data or {}).get("WarmwasserVollUm")

    @property
    def extra_state_attributes(self) -> dict:
        # why it is empty, what was seen (minutes, rise per minute), and which temperature stops the heat pump (learned)
        learned = self.coordinator.water_learned.get("sensor")
        return {**self.coordinator.water_info, "stop_sensor": None if learned is None else ("bottom" if learned == 1 else "mid")}


class ProxonRoomWarmAt(_Moving, ProxonEntity, SensorEntity):
    """When the room, below its target now, will probably be warm (room_eta.py): from how fast it gets warmer, else from its
    own earlier warm-ups while its heating panel heats. Empty at the target or while it doesn't get warmer."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, coordinator, room: int) -> None:
        super().__init__(coordinator, f"NBE{room}WarmUm", "room_warm_at", device=room_device(coordinator, room))
        self._room = room

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def native_value(self):
        return (self.coordinator.data or {}).get(f"NBE{self._room}WarmUm")

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.room_eta.details(self._room)


class ProxonOutlook(ProxonEntity, SensorEntity):
    """The unit's power for the next 7 days, expected from the weather forecast and its own days (outlook.py); each day's
    temperature, heat, COP, power, cost and defrosts as the attribute "days"."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "AusblickStrom", "outlook_power")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.outlook.add_listener(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> float | None:
        days = self.coordinator.outlook.days
        return round(sum(d["power"] for d in days), 1) if days else None

    @property
    def extra_state_attributes(self) -> dict:
        o = self.coordinator.outlook
        costs = [d["cost"] for d in o.days if d.get("cost") is not None]
        return {"days": o.days, "heat": round(sum(d["heat"] for d in o.days), 1) if o.days else None,
                "cost": round(sum(costs), 2) if costs and len(costs) == len(o.days) else None,
                "weather_entity": o.weather, "learned_days": (o.model or {}).get("n")}


class ProxonComfort(ProxonEntity, SensorEntity):
    """How much of yesterday all rooms were within their comfort range (not more than 0.5 K under, 1 K over the target);
    every day per room (average, hours too cold, too warm, window open) as the attribute "days" for the reviews."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"days"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "KomfortGestern", "comfort_yesterday")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> float | None:
        return self.coordinator.comfort_days.yesterday_share()

    @property
    def extra_state_attributes(self) -> dict:
        c = self.coordinator.comfort_days
        return {"days": c.days, "today": c.point()}


class ProxonHouse(ProxonEntity, SensorEntity):
    """The house's heat loss (W/K) from the unit's days; heating limit, heat a year and the rough class as attributes."""

    _attr_native_unit_of_measurement = "W/K"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "HausHeizverlust", "house_heat_loss")

    @property
    def available(self) -> bool:
        return True

    def _check(self) -> dict | None:
        return HOUSE.check(self.coordinator.heat.days, self.coordinator.living_area, dt_util.now().date(), self.coordinator.panel_power)

    @property
    def native_value(self) -> float | None:
        c = self._check()
        return c["heat_loss"] if c else None

    @property
    def extra_state_attributes(self) -> dict:
        c = self._check() or {"days": HOUSE.heating_days(self.coordinator.heat.days)}
        return {k: c.get(k) for k in ("basis", "panels", "day_kwh_0", "per_degree_kwh", "limit", "year_kwh", "year_estimated", "days", "area", "load", "load_m2", "year_kwh_m2",
                                      "class", "class_to")}


class ProxonHeaterMonth(ProxonEntity, SensorEntity):
    """The immersion heater's energy this month; hours, starts, cost and the part the hot-water boost caused as attributes."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "HeizstabMonat", "heater_month")

    @property
    def available(self) -> bool:
        return True

    def _days(self) -> list[dict]:
        """The finished days and today so far."""
        heat = self.coordinator.heat
        today = heat.day_point()
        return [*(p for p in heat.days if not today or p.get("d") != today["d"]), *([today] if today else [])]

    def _balance(self) -> dict | None:
        return ROD.month_balance(self._days(), dt_util.now().strftime("%Y-%m-"))

    @property
    def native_value(self) -> float | None:
        b = self._balance()
        return b["kwh"] if b else None

    @property
    def extra_state_attributes(self) -> dict:
        days = self._days()
        b = ROD.month_balance(days, dt_util.now().strftime("%Y-%m-")) or {}
        return {**{k: b.get(k) for k in ("hours", "starts", "cost", "boost_hours", "boost_share", "days_on")}, "often_days": ROD.often(days)}


class ProxonMilestones(ProxonEntity, SensorEntity):
    """How many milestones were reached; each (kind, value, day) and the next one with its progress as attributes."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "Meilensteine", "milestones")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.milestones.add_listener(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> int:
        return len(self.coordinator.milestones.items)

    @property
    def extra_state_attributes(self) -> dict:
        m = self.coordinator.milestones
        return {"reached": m.items, "next": m.next}
