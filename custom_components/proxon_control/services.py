"""Actions: set one phase of the weekly ventilation schedule, copy one day to other days, set a room's schedule."""
from __future__ import annotations

from datetime import time, timedelta

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .backup import BackupError, async_import, export
from .const import DOMAIN
from .coordinator import ProxonCoordinator
from .energy_dashboard import async_add as async_add_energy
from .entity import schedule_device
from .registers import ROOM_COUNT
from .schedule import DAYS, ScheduleError, plan_day, read_day, set_phase, unit_clock
from .trial import KINDS as TRIAL_KINDS
from .units import several

ATTR_CONFIG_ENTRY = "config_entry_id"
SERVICE_SET_PHASE = "set_schedule_phase"
SERVICE_COPY_DAY = "copy_schedule_day"
SERVICE_ROOM_PLAN = "set_room_plan"
SERVICE_EXPORT = "export_data"
SERVICE_IMPORT = "import_data"
SERVICE_ENERGY = "add_to_energy_dashboard"
SERVICE_LIMITS = "set_room_limits"
SERVICE_SAVE_SETTINGS = "save_settings"
SERVICE_RESTORE_SETTINGS = "restore_settings"
SERVICE_PAUSE = "pause_automations"
SERVICE_KEEP_SETTINGS = "keep_settings"
SERVICE_RUN_QUICK = "run_quick_action"
SERVICE_STOP_QUICK = "stop_quick_action"
SERVICE_EXTEND_QUICK = "extend_quick_action"
SERVICE_SET_QUICK = "set_quick_actions"
SERVICE_START_TEST = "start_savings_test"
SERVICE_STOP_TEST = "stop_savings_test"
SERVICE_FINISH_TEST = "finish_savings_test"
EXPORT_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string})
IMPORT_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string, vol.Required("data"): dict})
TEMP = vol.Any(None, vol.All(vol.Coerce(float), vol.Range(min=10, max=30)))
LIMITS_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY): cv.string,
        vol.Required("room"): vol.All(vol.Coerce(int), vol.Range(min=0, max=20)),
        vol.Optional("min_temp"): TEMP,
        vol.Optional("max_temp"): TEMP,
    }
)
PERIOD = vol.Match(r"^([01]\d|2[0-3]):[0-5]\d-([01]\d|2[0-3]):[0-5]\d$")
QUICK_RUN_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string, vol.Required("action"): vol.All(vol.Coerce(int), vol.Range(min=1, max=8))})
QUICK_EXTEND_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string,
                                   vol.Optional("minutes", default=15): vol.All(vol.Coerce(int), vol.Range(min=1, max=240))})
QUICK_SET_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string, vol.Required("actions"): list})
TEST_START_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string, vol.Required("kind"): vol.In(list(TRIAL_KINDS)),
                                vol.Required("value"): vol.Coerce(float)})
TEST_FINISH_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string, vol.Required("choice"): vol.In(["a", "b", "extend"])})
RESTORE_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY): cv.string, vol.Required("time"): cv.string})
ROOM_PLAN_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY): cv.string,
        vol.Required("room"): vol.All(vol.Coerce(int), vol.Range(min=0, max=20)),
        vol.Optional("on"): cv.boolean,
        vol.Optional("comfort"): vol.All(vol.Coerce(float), vol.Range(min=10, max=28)),
        vol.Optional("eco"): vol.All(vol.Coerce(float), vol.Range(min=10, max=28)),
        vol.Optional("weekdays"): vol.All(cv.ensure_list, [PERIOD], vol.Length(max=2)),
        vol.Optional("weekend"): vol.All(cv.ensure_list, [PERIOD], vol.Length(max=2)),
    }
)

DAY_NAMES = {
    "de": ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"),
    "en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"),
}

SET_PHASE_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY): cv.string,
        vol.Required("day"): vol.In(DAYS),
        vol.Required("phase"): vol.All(vol.Coerce(int), vol.Range(min=1, max=3)),
        vol.Optional("start"): cv.time,
        vol.Optional("end"): cv.time,
        vol.Required("level"): vol.All(vol.Coerce(int), vol.Range(min=0, max=4)),
    }
)
PAUSE_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY): cv.string,
        vol.Exclusive("minutes", "end"): vol.All(vol.Coerce(int), vol.Range(min=1, max=7 * 24 * 60)),
        vol.Exclusive("until", "end"): cv.datetime,
    }
)
COPY_DAY_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY): cv.string,
        vol.Required("source_day"): vol.In(DAYS),
        vol.Required("target_days"): vol.All(cv.ensure_list, [vol.In(DAYS)], vol.Length(min=1)),
    }
)


def _minutes(value: time | None) -> int | None:
    return None if value is None else value.hour * 60 + value.minute


def day_name(hass: HomeAssistant, day: int) -> str:
    lang = "de" if (hass.config.language or "").startswith("de") else "en"
    return DAY_NAMES[lang][day]


def schedule_day_device(hass: HomeAssistant, coordinator: ProxonCoordinator, day: int):
    """The device of one weekday of the ventilation schedule ("Proxon Zeitprogramm Montag")."""
    german = (hass.config.language or "").startswith("de")
    return schedule_device(coordinator, day, day_name(hass, day), "Zeitprogramm" if german else "schedule")


def _entry(hass: HomeAssistant, entry_id: str | None):
    loaded = [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]
    if entry_id:
        loaded = [e for e in loaded if e.entry_id == entry_id]
    elif several(hass):  # also while the other one isn't loaded: never the wrong unit
        loaded = []
    if len(loaded) != 1:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="schedule_no_entry")
    return loaded[0]


def _coordinator(hass: HomeAssistant, entry_id: str | None) -> ProxonCoordinator:
    return _entry(hass, entry_id).runtime_data


def _fail(hass: HomeAssistant, day: int, err: ScheduleError) -> ServiceValidationError:
    return ServiceValidationError(
        translation_domain=DOMAIN, translation_key=err.key, translation_placeholders={"day": day_name(hass, day), **err.placeholders}
    )


def _phases(hass: HomeAssistant, coordinator: ProxonCoordinator, day: int):
    phases = read_day(coordinator.data or {}, day)
    if phases is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="schedule_not_loaded")
    return phases


async def _write(coordinator: ProxonCoordinator, writes: list[tuple[str, int]]) -> None:
    for key, value in writes:
        await coordinator.async_write(key, value)


async def async_set_phase(
    hass: HomeAssistant, coordinator: ProxonCoordinator, day: int, phase: int, start: int | None, end: int | None, level: int | None,
) -> None:
    """Change one phase (0-2) of a day: start/end in minutes after midnight, None = keep; level None = keep. Checked against
    the unit's rules first (a translated error says why a change isn't possible)."""
    old = _phases(hass, coordinator, day)
    new = set_phase(old, phase, start, end, old[phase].level if level is None else level)
    try:
        writes = plan_day(day, old, new, unit_clock(coordinator.data or {}))
    except ScheduleError as err:
        raise _fail(hass, day, err) from err
    await _write(coordinator, writes)


async def async_copy_day(hass: HomeAssistant, coordinator: ProxonCoordinator, source: int, targets: list[int]) -> None:
    """Copy one day's phases to other days. Every day is checked first: nothing is written unless all can take the copy."""
    phases = _phases(hass, coordinator, source)
    now = unit_clock(coordinator.data or {})
    plans: list[list[tuple[str, int]]] = []
    for day in dict.fromkeys(targets):
        if day == source:
            continue
        try:
            # phases across midnight come from a day the unit already holds: they may be copied
            plans.append(plan_day(day, _phases(hass, coordinator, day), phases, now, allow_overnight=True))
        except ScheduleError as err:
            raise _fail(hass, day, err) from err
    for writes in plans:
        await _write(coordinator, writes)


def async_setup_services(hass: HomeAssistant) -> None:
    async def set_schedule_phase(call: ServiceCall) -> None:
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        await async_set_phase(
            hass, coordinator, DAYS.index(call.data["day"]), call.data["phase"] - 1,
            _minutes(call.data.get("start")), _minutes(call.data.get("end")), call.data["level"],
        )

    async def copy_schedule_day(call: ServiceCall) -> None:
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        await async_copy_day(hass, coordinator, DAYS.index(call.data["source_day"]), [DAYS.index(d) for d in call.data["target_days"]])

    hass.services.async_register(DOMAIN, SERVICE_SET_PHASE, set_schedule_phase, schema=SET_PHASE_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_COPY_DAY, copy_schedule_day, schema=COPY_DAY_SCHEMA)

    async def set_room_plan(call: ServiceCall) -> None:
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        plan: dict = {k: call.data[k] for k in ("on", "comfort", "eco") if k in call.data}
        for key, short in (("weekdays", "wd"), ("weekend", "we")):
            if key in call.data:
                plan[short] = [p.split("-") for p in call.data[key]]
        await coordinator.room_plan.async_set_room(call.data["room"], plan)

    hass.services.async_register(DOMAIN, SERVICE_ROOM_PLAN, set_room_plan, schema=ROOM_PLAN_SCHEMA)

    async def export_data(call: ServiceCall) -> ServiceResponse:
        return export(_coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)))

    async def import_data(call: ServiceCall) -> ServiceResponse:
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        try:
            return dict(await async_import(coordinator, call.data["data"]))
        except BackupError as err:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="backup_invalid",
                                         translation_placeholders={"reason": str(err)}) from err

    async def add_to_energy_dashboard(call: ServiceCall) -> ServiceResponse:
        return dict(await async_add_energy(hass, _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))))

    async def set_room_limits(call: ServiceCall) -> None:
        # the lowest and highest target of a room; a limit left out is none. Admins only: it limits what the others may set
        _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).set_room_limits(call.data["room"], call.data.get("min_temp"), call.data.get("max_temp"))

    async_register_admin_service(hass, DOMAIN, SERVICE_LIMITS, set_room_limits, schema=LIMITS_SCHEMA)

    async def save_settings(call: ServiceCall) -> ServiceResponse:
        # a snapshot of the unit's settings now (room targets, schedule, mode, hot water, ...), kept to put back later
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        rooms = [n for n in range(ROOM_COUNT) if isinstance((coordinator.data or {}).get(f"NBE{n}Temperatur"), (int, float))]
        snap = coordinator.settings_backup.save(coordinator.data or {}, rooms, dt_util.utcnow())
        return {"time": snap["t"]}

    async def restore_settings(call: ServiceCall) -> None:
        # puts a snapshot back (what differs from now); admins only: it changes many settings at once
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        failed = await coordinator.settings_backup.async_restore(call.data["time"])
        if failed:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="settings_restore_failed",
                                     translation_placeholders={"items": ", ".join(failed)})

    hass.services.async_register(DOMAIN, SERVICE_SAVE_SETTINGS, save_settings, schema=EXPORT_SCHEMA, supports_response=SupportsResponse.OPTIONAL)
    async_register_admin_service(hass, DOMAIN, SERVICE_RESTORE_SETTINGS, restore_settings, schema=RESTORE_SCHEMA)

    async def pause_automations(call: ServiceCall) -> None:
        # all automatic functions held: for minutes, until a time, or until the switch "Automations paused" is switched off
        until = call.data.get("until")
        if "minutes" in call.data:
            until = dt_util.utcnow() + timedelta(minutes=call.data["minutes"])
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).pause.async_start(until)

    hass.services.async_register(DOMAIN, SERVICE_PAUSE, pause_automations, schema=PAUSE_SCHEMA)

    async def keep_settings(call: ServiceCall) -> None:
        # settings that differ after a break are fine as they are: the notice ends
        coordinator = _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY))
        coordinator.outage.confirm()
        coordinator.outage_changes = []
        coordinator.async_set_updated_data({**(coordinator.data or {}), "EinstellungenNachAusfall": 0.0})

    hass.services.async_register(DOMAIN, SERVICE_KEEP_SETTINGS, keep_settings, schema=EXPORT_SCHEMA)

    async def run_quick_action(call: ServiceCall) -> None:
        # one of the page's quick actions (1 = the first); a running one ends first
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).quick.async_run(call.data["action"] - 1)

    async def stop_quick_action(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).quick.async_stop()

    async def extend_quick_action(call: ServiceCall) -> None:
        # the running one ends later
        _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).quick.extend(call.data["minutes"])

    async def set_quick_actions(call: ServiceCall) -> None:
        # the quick actions themselves (for everybody's page); admins only
        _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).quick.set_actions(call.data["actions"])

    hass.services.async_register(DOMAIN, SERVICE_RUN_QUICK, run_quick_action, schema=QUICK_RUN_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_STOP_QUICK, stop_quick_action, schema=EXPORT_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_EXTEND_QUICK, extend_quick_action, schema=QUICK_EXTEND_SCHEMA)
    async_register_admin_service(hass, DOMAIN, SERVICE_SET_QUICK, set_quick_actions, schema=QUICK_SET_SCHEMA)

    # the savings test (trial.py); admins only: it changes a setting for weeks
    async def start_savings_test(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).trial.async_begin(call.data["kind"], call.data["value"])

    async def stop_savings_test(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).trial.async_stop()

    async def finish_savings_test(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY)).trial.async_finish(call.data["choice"])

    async_register_admin_service(hass, DOMAIN, SERVICE_START_TEST, start_savings_test, schema=TEST_START_SCHEMA)
    async_register_admin_service(hass, DOMAIN, SERVICE_STOP_TEST, stop_savings_test, schema=EXPORT_SCHEMA)
    async_register_admin_service(hass, DOMAIN, SERVICE_FINISH_TEST, finish_savings_test, schema=TEST_FINISH_SCHEMA)
    async_register_admin_service(hass, DOMAIN, SERVICE_ENERGY, add_to_energy_dashboard, schema=EXPORT_SCHEMA,
                                 supports_response=SupportsResponse.OPTIONAL)
    hass.services.async_register(DOMAIN, SERVICE_EXPORT, export_data, schema=EXPORT_SCHEMA, supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, SERVICE_IMPORT, import_data, schema=IMPORT_SCHEMA, supports_response=SupportsResponse.OPTIONAL)
