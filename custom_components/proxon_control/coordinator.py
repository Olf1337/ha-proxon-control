"""Reads all values at the chosen interval (default 10 seconds) and writes changes with read-back."""
from __future__ import annotations

import asyncio
from collections import deque
from datetime import UTC, date, datetime, timedelta
import logging
import math
from statistics import median
import time
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import TemperatureConverter

from .activity import async_note, async_note_change, fault_open, room
from .api import AuthError, BridgeApi, DirectApi, HybridApi, ProxonError, WriteNotAccepted
from .bypass_watch import BypassWatch
from .change_log import ChangeLog
from .comfort_days import ComfortDays
from .const import (
    CONF_AIRFLOW,
    CONF_HEAT_COMPARE_PRICE,
    CONF_LIVING_AREA,
    CONF_PANEL_POWER,
    CONF_READ_ONLY,
    CONF_ROOM_LIMITS,
    CONF_SCAN_INTERVAL,
    CONF_SHOWER_FLOW,
    CONF_SHOWER_TEMP,
    CONF_WATER_HEATER_POWER,
    CONF_WATER_PUMP_POWER,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SHOWER_FLOW,
    DEFAULT_SHOWER_TEMP,
    DEFAULT_WATER_HEATER_POWER,
    DEFAULT_WATER_PUMP_POWER,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)
from .cool_dew import PAUSE as COOL_PAUSE
from .cool_dew import CoolDew
from .fault_log import FaultLog
from .filter_log import FilterLog
from .heat import DEFAULT_AIRFLOW, LEVELS, HeatTracker, heat_now
from .link_quality import NEED as LINK_NEED
from .link_quality import LinkQuality
from .mold import MoldWatch
from .mold_air import MoldAir
from .outage import OutageCheck
from .outdoor_check import OutdoorCheck
from .panel_check import PanelCheck
from .registers import (
    MODE_COMFORT,
    MODE_SUMMER,
    MODE_WINTER,
    ROOM_COUNT,
    SCHEDULE_KEYS,
    HeatingTracker,
    active_faults,
    allowed_during_fault,
    hot_liters,
    room_target,
    room_write,
    shower_minutes,
    t300_faults,
)
from .repairs_watch import note_reachable
from .room_eta import RoomEta
from .run_profile import RunProfile
from .runtime import MAX_GAP_SECONDS, RuntimeTracker
from .schedule import clock_drift
from .settings_backup import take as take_settings
from .trace import ChangeTrace
from .water_log import WaterLog
from .windows import WindowWatch

if TYPE_CHECKING:
    from .backup import AutoBackup
    from .comfort_manager import ComfortManager
    from .demo import DemoApi
    from .energy_manager import EnergyManager
    from .holiday import HolidayMode
    from .milestones import Milestones
    from .outlook import Outlook
    from .party import PartyMode
    from .pause import AutomationPause
    from .quick import QuickActions
    from .report import MonthlyReport
    from .room_plan import RoomPlan
    from .settings_backup import SettingsBackup
    from .trial import Trial

_LOGGER = logging.getLogger(__name__)
LIMIT_RETRY = 300  # seconds: a room target outside its limits is put back at most this often
RUNTIME_SAVE_EVERY = 120  # seconds: days, counters and curves lost at most this much after a crash
TRACE_SAVE_EVERY = 300

# the weekly schedule changes rarely: read it every 5 minutes, not with every query
SCHEDULE_SECONDS = 300
# a standing fault is reported by the unit only now and then (seen on a real unit: for 30-90 seconds about every 10 minutes,
# all fault words 0 in between): a fault counts until the unit has reported none for this long
FAULT_HOLD = timedelta(minutes=15)


class ProxonCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """The values of the unit (numbers, plus room names and the connection path as text) and the managers using them."""

    # set up by __init__ before the entities are created
    holiday: HolidayMode
    energy: EnergyManager
    comfort: ComfortManager
    report: MonthlyReport
    outlook: Outlook
    milestones: Milestones
    backup: AutoBackup
    party: PartyMode
    pause: AutomationPause
    room_plan: RoomPlan
    settings_backup: SettingsBackup
    quick: QuickActions
    trial: Trial

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: HybridApi | DirectApi | BridgeApi | DemoApi) -> None:
        seconds = int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
        seconds = max(MIN_SCAN_INTERVAL, min(MAX_SCAN_INTERVAL, seconds))
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(seconds=seconds))
        self.entry = entry
        self.api = api
        self._rooms_logged = False
        self._schedule: dict[str, float] = {}
        self._schedule_read_at: float | None = None
        self.schedule_later = False  # the first reading leaves the weekly schedule out, a second one right after the start brings it
        # the last write the unit didn't take (shown by the sensor "Last write error")
        self.last_write_error: dict | None = None
        self.write_errors = 0
        self.device_id: str | None = None  # the appliance's device (rooms and schedule days are linked to it)
        # how this household showers (°C, l/min): for the shower supply and its target
        self.shower = (float(entry.options.get(CONF_SHOWER_TEMP, DEFAULT_SHOWER_TEMP)), float(entry.options.get(CONF_SHOWER_FLOW, DEFAULT_SHOWER_FLOW)))
        # the air volume of each fan level (m3/h): entered from the commissioning report, else estimated
        self.airflow = {n: float(entry.options.get(CONF_AIRFLOW.format(n), DEFAULT_AIRFLOW[n])) for n in LEVELS}
        # each room's heating panel power (W), as entered: its energy today is its running time x this
        self.panel_power = {i: float(w) for i in range(ROOM_COUNT)
                            if isinstance(w := entry.options.get(CONF_PANEL_POWER.format(i)), (int, float)) and w > 0}
        # today's heat of heat exchanger and heat pump (kept across restarts with the runtime counters)
        self.heat = HeatTracker()
        # an open window seen from a room's falling temperature; optionally its heating panel locked meanwhile
        self.windows = WindowWatch()
        self.window_lock = False
        self._window_locked: set[int] = set()
        self._retry_at: datetime | None = None  # the mould or window watch couldn't write: not tried again before
        self._window_busy = False
        # a heating panel that heats for hours without the room getting warmer
        self.panel_check = PanelCheck()
        # when a room below its target will be warm (its rise now, else its own learned rate; kept across restarts)
        self.room_eta = RoomEta()
        # the unit's faults over time (kept across restarts), for the page's review
        self.fault_log = FaultLog()
        # whether the bypass flap opens and closes as the air says it should
        self.bypass_watch = BypassWatch()
        # who changed what at the unit, and when (kept across restarts), for the page's review
        self.change_log = ChangeLog()
        # every filter change (kept across restarts), for the page's review
        self.filter_log = FilterLog()
        # every heating of the hot-water tank, and how the heat pump runs by outdoor temperature (both kept across restarts)
        self.water_log = WaterLog()
        self.run_profile = RunProfile()
        # cooling near the dew point; with the protection on (switch), the cooling is paused meanwhile
        self.cool_dew = CoolDew()
        # after a break (power cut, no network, Home Assistant off): settings that differ from before it (kept across restarts)
        self.outage = OutageCheck()
        self.outage_changes: list[dict] = []
        self._writes = 0  # own writes so far, and per value: which of them, and what the unit reported after it
        self._written: dict[str, tuple[int, Any]] = {}
        self._demo_outage = False
        # the fresh air sensor against the weather service's temperature (kept across restarts)
        self.outdoor_check = OutdoorCheck()
        self.link = LinkQuality()  # requests in the home network that had to be sent again
        if (home := getattr(api, "local", None)) is not None:
            self.link.drops = home.drops
        self.cool_guard = False
        self.cool_paused_at: datetime | None = None
        self._cool_busy = False
        # mould risk per room (humidity at the coldest spot of its walls); optionally the fans one level up meanwhile
        self.mold = MoldWatch()
        self.mold_vent = False
        self.mold_raised: tuple[int, int] | None = None  # (level before, level set) while the fans are up
        self._mold_busy = False
        self._mold_noted: date | None = None
        self.mold_air = MoldAir()  # in ECO Comfort: short bursts of boost ventilation instead
        # a room target outside its limits (set at the room panel or in the Proxon app) is put back - at most every few minutes
        self._limit_fixed: dict[int, float] = {}
        self._limit_busy = False
        # below how many minutes of shower supply "hot water low" comes on (set by its number entity, restored at start)
        self.shower_low_limit = 10.0
        # when the unit last answered a full reading (for the sensor "Last successful reading"; stays when a reading fails)
        self.last_success: datetime | None = None
        # the hot water's middle temperature while it is being heated: (time, degrees), for 'full at about'
        self._water_rise: deque[tuple[datetime, float]] = deque(maxlen=720)
        # and the tank's average (middle and bottom), for when the middle doesn't rise yet (cold water came in at the bottom)
        self._water_avg: deque[tuple[datetime, float]] = deque(maxlen=720)
        # and the bottom's temperature: on some units the heat pump stops when the bottom reaches the target, not the middle
        self._water_low: deque[tuple[datetime, float]] = deque(maxlen=720)
        # middle, bottom and target of the last reading while the heat pump loaded (to see which one stopped it)
        self._water_last: tuple[float, float, float] | None = None
        # learned from this unit's heatings (kept across restarts): how fast the tank's average rises, how far below the target
        # it is when the heating stops, and which temperature stops it ("sensor": 0 the middle, 1 the bottom; missing until seen)
        self.water_learned: dict[str, float] = {"rate": WATER_AVG_RATE, "lag": WATER_AVG_LAG}
        self.water_info: dict[str, Any] = {}
        # the times 'full at about' gave over the last minutes (time of the reading, time it said), and since when it has
        # given one without a gap: what is shown is their middle, and only once it has been there a moment
        self._water_eta: deque[tuple[datetime, datetime]] = deque(maxlen=120)
        self._water_eta_since: datetime | None = None
        # how often / how long compressor and immersion heater ran today (kept across restarts)
        self.runtime = RuntimeTracker()
        # comfort per room and day (too cold, too warm, window open) for the reviews
        self.comfort_days = ComfortDays()
        # which rooms' heating elements heat, by the unit's thresholds (needs the previous state: switch-on/off gap)
        self.heating = HeatingTracker()
        # the last fault words the unit reported, and when (see faults())
        self.last_fault: tuple[Any, dict[str, int]] | None = None
        self._runtime_store: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.runtime")
        # every change of the switching values, with the temperatures of that moment (for the diagnostics download)
        self.trace = ChangeTrace()
        self._trace_store: Store[list] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.trace")
        # when the stores were last handed over for writing (monotonic seconds). Store.async_delay_save pushes its write back
        # with every call, so calling it on every query (every 10 s) never wrote while Home Assistant ran - only at its stop
        self._runtime_saved = self._trace_saved = float("-inf")
        self._trace_dirty = False

    async def async_load_runtime(self) -> None:
        self.trace.load(await self._trace_store.async_load())
        stored = await self._runtime_store.async_load() or {}
        self.runtime.load(stored)
        self.heat.load(stored.get(HEAT_STORE_KEY) if isinstance(stored, dict) else None)
        self.comfort_days.load(stored.get(COMFORT_STORE_KEY) if isinstance(stored, dict) else None)
        self.room_eta.load(stored.get(ROOM_ETA_STORE_KEY) if isinstance(stored, dict) else None)
        self.fault_log.load(stored.get(FAULT_LOG_STORE_KEY) if isinstance(stored, dict) else None)
        self.change_log.load(stored.get(CHANGE_LOG_STORE_KEY) if isinstance(stored, dict) else None)
        self.filter_log.load(stored.get(FILTER_LOG_STORE_KEY) if isinstance(stored, dict) else None)
        self.water_log.load(stored.get(WATER_LOG_STORE_KEY) if isinstance(stored, dict) else None)
        self.run_profile.load(stored.get(RUN_PROFILE_STORE_KEY) if isinstance(stored, dict) else None)
        self.outage.load(stored.get(OUTAGE_STORE_KEY) if isinstance(stored, dict) else None)
        self.outdoor_check.load(stored.get(OUTDOOR_STORE_KEY) if isinstance(stored, dict) else None)
        self.link.load(stored.get(LINK_STORE_KEY) if isinstance(stored, dict) else None)
        self.link.drops.load(stored.get(DROPS_STORE_KEY) if isinstance(stored, dict) else None)
        auto = stored.get(AUTO_STORE_KEY) if isinstance(stored, dict) else None  # changed by the mould and the window watch, still to go back
        if isinstance(auto, dict):
            raised, locked = auto.get("raised"), auto.get("locked")
            if isinstance(raised, list) and len(raised) == 2 and all(isinstance(v, int) for v in raised):
                self.mold_raised = (raised[0], raised[1])
            if isinstance(locked, list):
                self._window_locked = {n for n in locked if isinstance(n, int)}
        cool = stored.get(COOL_STORE_KEY) if isinstance(stored, dict) else None  # a cooling paused before the restart
        if isinstance(cool, str):
            self.cool_paused_at = dt_util.parse_datetime(cool)
        if self.entry.unique_id == "demo":  # the demo shows its curves and months at once (values missing on a day are added)
            from .demo import fill_days

            self.heat.d.days = fill_days(self.heat.d.days or [], dt_util.now().date())
            from .demo import demo_changes, demo_comfort_days, demo_faults, demo_filters

            if not self.fault_log.events:
                self.fault_log.load(demo_faults(dt_util.utcnow()))
            if not self.change_log.events:
                self.change_log.load(demo_changes(dt_util.utcnow()))
            if not self.filter_log.events:
                self.filter_log.load(demo_filters(dt_util.utcnow()))
            from .demo import demo_charges, demo_link_hours, demo_outdoor_hours, demo_run_days

            if not self.water_log.events:
                self.water_log.load(demo_charges(dt_util.utcnow()))
            if len(self.run_profile.days) < 14:
                self.run_profile.load(demo_run_days(self.heat.days))

            if self.link.requests < LINK_NEED:
                self.link.load(demo_link_hours(dt_util.utcnow()))
            if not self.outdoor_check.hours:
                self.outdoor_check.load(demo_outdoor_hours(dt_util.now()))
            # the demo shows a break with changed settings once (the first reading compares with altered settings)
            self._demo_outage = not (isinstance(stored, dict) and OUTAGE_STORE_KEY in stored)

            had = {p["d"] for p in self.comfort_days.days}
            self.comfort_days.days = sorted([*self.comfort_days.days, *(p for p in demo_comfort_days(dt_util.now().date()) if p["d"] not in had)],
                                            key=lambda p: p["d"])
        learned = stored.get(WATER_STORE_KEY) if isinstance(stored, dict) else None
        if isinstance(learned, dict):
            for key, (lo, hi) in WATER_LEARN_LIMITS.items():
                if isinstance(learned.get(key), (int, float)) and lo <= learned[key] <= hi:
                    self.water_learned[key] = float(learned[key])

    def _save_soon(self) -> None:
        """Hands the stores over for writing at most every RUNTIME_SAVE_EVERY / TRACE_SAVE_EVERY seconds."""
        mono = time.monotonic()
        if mono - self._runtime_saved >= RUNTIME_SAVE_EVERY:
            self._runtime_saved = mono
            self._runtime_store.async_delay_save(self._runtime_dump)
        if self._trace_dirty and mono - self._trace_saved >= TRACE_SAVE_EVERY:
            self._trace_saved, self._trace_dirty = mono, False
            self._trace_store.async_delay_save(self.trace.dump)

    async def async_save_now(self) -> None:
        """Writes both stores at once (when the integration is unloaded or reloaded); a write still pending is dropped."""
        await self._runtime_store.async_save(self._runtime_dump())
        await self._trace_store.async_save(self.trace.dump())

    @property
    def link_counts(self) -> tuple[int, int] | None:
        """The connection's counters in the home network, or None when it isn't used."""
        return getattr(self.api, "link_counts", None)

    def _runtime_dump(self) -> dict:
        return {**self.runtime.dump(), WATER_STORE_KEY: dict(self.water_learned), HEAT_STORE_KEY: self.heat.dump(),
                COMFORT_STORE_KEY: self.comfort_days.dump(), ROOM_ETA_STORE_KEY: self.room_eta.dump(),
                FAULT_LOG_STORE_KEY: self.fault_log.dump(), CHANGE_LOG_STORE_KEY: self.change_log.dump(),
                FILTER_LOG_STORE_KEY: self.filter_log.dump(), OUTAGE_STORE_KEY: self.outage.dump(),
                OUTDOOR_STORE_KEY: self.outdoor_check.dump(), WATER_LOG_STORE_KEY: self.water_log.dump(),
                RUN_PROFILE_STORE_KEY: self.run_profile.dump(), LINK_STORE_KEY: self.link.dump(), DROPS_STORE_KEY: self.link.drops.dump(),
                COOL_STORE_KEY: self.cool_paused_at.isoformat() if self.cool_paused_at else None,
                AUTO_STORE_KEY: {"raised": list(self.mold_raised) if self.mold_raised else None, "locked": sorted(self._window_locked)}}

    @property
    def heat_compare_price(self) -> float | None:
        """A price per kWh of heat to compare with (ct/kWh, e.g. gas), or None when not set."""
        value = (self.config_entry.options if self.config_entry else {}).get(CONF_HEAT_COMPARE_PRICE)
        return float(value) if isinstance(value, (int, float)) and value > 0 else None

    @property
    def living_area(self) -> float | None:
        """The living area (m², for the house check), or None when not entered."""
        value = (self.config_entry.options if self.config_entry else {}).get(CONF_LIVING_AREA)
        return float(value) if isinstance(value, (int, float)) and value > 0 else None

    def room_limits(self, room: int) -> tuple[float | None, float | None]:
        """The lowest and highest target this room may be set to (None: no limit)."""
        options = self.config_entry.options if self.config_entry else {}
        pair = (options.get(CONF_ROOM_LIMITS) or {}).get(str(room)) or [None, None]
        low, high = (float(v) if isinstance(v, (int, float)) else None for v in (list(pair) + [None, None])[:2])
        return low, high

    def set_room_limits(self, room: int, low: float | None, high: float | None) -> None:
        if low is not None and high is not None and low > high:
            low, high = high, low
        entry = self.config_entry
        if entry:
            limits = {k: v for k, v in (entry.options.get(CONF_ROOM_LIMITS) or {}).items() if k != str(room)}
            if low is not None or high is not None:
                limits[str(room)] = [low, high]
            options = {k: v for k, v in entry.options.items() if k != CONF_ROOM_LIMITS}
            if limits:
                options[CONF_ROOM_LIMITS] = limits
            self.hass.config_entries.async_update_entry(entry, options=options)
        self._limit_fixed.pop(room, None)
        self.async_update_listeners()
        if self.data and self.limits_outside(self.data) and not self._limit_busy and not self.read_only and not self.held:
            self.hass.async_create_task(self._limits_back(dict(self.data)))

    def clamp_target(self, room: int, target: float) -> float:
        """A target within the room's limits (the other rooms than the living room take whole degrees only)."""
        low, high = self.room_limits(room)
        if room:
            low, high = (math.ceil(low) if low is not None else None), (math.floor(high) if high is not None else None)
        if high is not None:
            target = min(target, high)
        if low is not None:
            target = max(target, low)
        return target

    def limits_outside(self, data: dict) -> list[int]:
        """The rooms whose target is outside their limits."""
        out = []
        for n in range(ROOM_COUNT):
            target = room_target(data, n)
            if isinstance(target, (int, float)) and abs(self.clamp_target(n, target) - target) > 0.01:
                out.append(n)
        return out

    async def _limits_back(self, data: dict) -> None:
        """A room target beyond its limits (changed at the room panel, in the Proxon app or by the party mode) is put back to
        the limit - each room at most every LIMIT_RETRY, so a unit that doesn't take it isn't written to all the time."""
        self._limit_busy = True
        try:
            now = time.monotonic()
            for n in self.limits_outside(data):
                if now - self._limit_fixed.get(n, -LIMIT_RETRY) < LIMIT_RETRY:
                    continue
                self._limit_fixed[n] = now
                if (target := room_target(data, n)) is None:
                    continue
                wanted = self.clamp_target(n, target)
                _LOGGER.info("Room %s: target %s outside its limits, set to %s", n, target, wanted)
                for key, value in room_write(data, n, wanted):
                    await self.async_write(key, value)
        except (KeyError, HomeAssistantError) as err:
            _LOGGER.warning("Room limits: target not put back: %s", err)
        finally:
            self._limit_busy = False

    def set_living_area(self, value: float) -> None:
        entry = self.config_entry
        if entry:
            options = {k: v for k, v in entry.options.items() if k != CONF_LIVING_AREA}
            if value > 0:
                options[CONF_LIVING_AREA] = float(value)
            self.hass.config_entries.async_update_entry(entry, options=options)
        self.async_update_listeners()

    def set_heat_compare_price(self, value: float) -> None:
        entry = self.config_entry
        if entry:
            options = {k: v for k, v in entry.options.items() if k != CONF_HEAT_COMPARE_PRICE}
            if value > 0:
                options[CONF_HEAT_COMPARE_PRICE] = float(value)
            self.hass.config_entries.async_update_entry(entry, options=options)
        self.async_update_listeners()

    def airflow_entered(self, level: int) -> bool:
        """Whether the air volume of this level was entered (else it is the estimate)."""
        return CONF_AIRFLOW.format(level) in (self.config_entry.options if self.config_entry else {})

    def set_airflow(self, level: int, value: float) -> None:
        """The air volume of a fan level (from its number entity): kept in the options, the heat values follow at the next
        reading - no reload needed."""
        self.airflow[level] = float(value)
        entry = self.config_entry
        if entry:
            self.hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_AIRFLOW.format(level): float(value)})
        if self.data is not None:
            data = dict(self.data)
            data.update(heat_now(data, self.airflow))
            self.data = data
        self.async_update_listeners()

    def panel_energy(self, data: dict) -> dict[str, float]:
        """Each heating panel's energy today and yesterday (kWh): its running time x its entered power."""
        out: dict[str, float] = {}
        for i, watts in self.panel_power.items():
            for day in ("Heute", "Gestern"):
                hours = data.get(f"NBE{i}HeizpanelLaufzeit{day}")
                if isinstance(hours, (int, float)):
                    out[f"NBE{i}HeizpanelEnergie{day}"] = round(hours * watts / 1000, 3)
        return out

    def set_panel_power(self, room: int, value: float) -> None:
        """A room's heating panel power (from its number entity; 0 = not known): kept in the options. Its energy sensor comes
        with it at once (sensor platform); no reload - that would rebuild the open page and close what is open there."""
        if value > 0:
            self.panel_power[room] = float(value)
        else:
            self.panel_power.pop(room, None)
        entry = self.config_entry
        if entry:
            options = {k: v for k, v in entry.options.items() if k != CONF_PANEL_POWER.format(room)}
            if value > 0:
                options[CONF_PANEL_POWER.format(room)] = float(value)
            self.hass.config_entries.async_update_entry(entry, options=options)
        if self.data is not None:
            data = {k: v for k, v in self.data.items() if not k.startswith(f"NBE{room}HeizpanelEnergie")}
            data.update(self.panel_energy(data))
            self.data = data
        self.async_update_listeners()

    def set_shower(self, temp: float | None = None, flow: float | None = None) -> None:
        """Change how this household showers (from its number entities): kept in the options (as the options dialog keeps
        it, only when it differs from the usual), and the shower supply recomputed at once - no reload needed."""
        self.shower = (float(temp) if temp is not None else self.shower[0], float(flow) if flow is not None else self.shower[1])
        entry = self.config_entry
        options = dict(entry.options) if entry else {}
        for key, value, usual in ((CONF_SHOWER_TEMP, self.shower[0], DEFAULT_SHOWER_TEMP), (CONF_SHOWER_FLOW, self.shower[1], DEFAULT_SHOWER_FLOW)):
            if value == usual:
                options.pop(key, None)
            else:
                options[key] = value
        if entry and options != dict(entry.options):
            self.hass.config_entries.async_update_entry(entry, options=options)
        if self.data is None:  # no reading yet (or the first failed): nothing to recompute, don't pretend a reading
            self.async_update_listeners()
            return
        data = dict(self.data)
        if (minutes := shower_minutes(data, *self.shower)) is not None:
            data["WarmwasserDuschminuten"] = minutes
            data["WarmwasserHeissLiter"] = hot_liters(data, self.shower[0])
        self.data = data  # not async_set_updated_data: that would also move the next reading
        self.async_update_listeners()

    async def _read(self) -> dict[str, Any]:
        """One reading. In the home network a failed one is tried again after a few seconds: the unit is often silent only for a
        moment (issue 18), and the values stay meanwhile. Not at the start, nor while the unit is known to be silent."""
        try:
            return await self.hass.async_add_executor_job(self.api.read)
        except AuthError:
            raise
        except ProxonError as err:
            if self.link_counts is None or not getattr(self.api, "resend", True) or self.last_success is None or not self.last_update_success:
                raise
            _LOGGER.debug("Reading failed, trying again in %s s: %s", READ_AGAIN_SECONDS, err)
        await asyncio.sleep(READ_AGAIN_SECONDS)
        return await self.hass.async_add_executor_job(self.api.read)

    async def _async_update_data(self) -> dict[str, Any]:
        since = self._writes
        later, self.schedule_later = self.schedule_later, False
        try:
            data: dict[str, Any] = await self._read()
            if not later and (self._schedule_read_at is None or time.monotonic() - self._schedule_read_at >= SCHEDULE_SECONDS):
                try:
                    self._schedule.update(await self.hass.async_add_executor_job(self.api.read_schedule))
                    self._schedule_read_at = time.monotonic()
                except ProxonError as err:
                    _LOGGER.warning("Reading the weekly schedule failed: %s", err)
            newer = self._written_since(since)
            self._remember_schedule(newer)
            data = {**data, **self._schedule, **newer}
            # how far the unit's clock is off (it can't be set over the network; the weekly schedule runs on it)
            if (drift := clock_drift(data, dt_util.now())) is not None:
                data["UhrAbweichung"] = float(drift)
            data.update(self.heating.update(data))
            data.update(self.water_power(data))
            now = dt_util.utcnow()
            data.update(self.water_full_steady(self.water_full(data, now), now))
            # the shower supply as this household showers (the unit's reading assumes 40 °C and 8 l/min)
            if (minutes := shower_minutes(data, *self.shower)) is not None:
                data["WarmwasserDuschminuten"] = minutes
                data["WarmwasserHeissLiter"] = hot_liters(data, self.shower[0])
            interval = self.update_interval.total_seconds() if self.update_interval else 0
            comfort = getattr(self, "comfort", None)
            if comfort is not None and "T300RelaisHeizstab" in data:  # for the heater's balance: how much the boost caused
                data["HeizstabBoostAktiv"] = 1.0 if comfort.boost.state.active else 0.0
            data.update(self.runtime.update(data, dt_util.now(), max(MAX_GAP_SECONDS, 3 * interval)))
            data.update(self.panel_energy(data))
            now_heat = heat_now(data, self.airflow)
            data.update(now_heat)
            energy = getattr(self, "energy", None)  # the electricity price, for what the heat costs
            price = energy.price_ct() if energy is not None else None
            data.update(self.heat.update(now_heat, data, dt_util.now(), max(MAX_GAP_SECONDS, 3 * interval), price))
            data.update(self.windows.update(data, dt_util.now()))
            rooms = [n for n in range(ROOM_COUNT) if isinstance(data.get(f"NBE{n}Temperatur"), (int, float))]
            self.comfort_days.update(data, rooms, {n for n in rooms if self.windows.is_open(n)}, dt_util.now(),
                                     max(MAX_GAP_SECONDS, 3 * interval))
            if ((self.window_lock and not self.held) or self._window_locked) and not self._window_busy and self._may_retry:
                self.hass.async_create_task(self._window_heaters(dict(data)))
            data.update(self.panel_check.update(data, dt_util.now(), {n for n in rooms if self.windows.is_open(n)}))
            data.update(self.mold.update(data, dt_util.now()))
            data.update(self.cool_dew.update(data, dt_util.utcnow()))
            if not self._cool_busy and not self.read_only:
                self.hass.async_create_task(self._cool_protect(dict(data)))
            data.update({k: v for k, v in self.room_eta.update(data, dt_util.now()).items() if v is not None})
            # the hot-water module's "change filter" is a reminder, not a fault (like in active_faults)
            data.update(self.bypass_watch.update(data, dt_util.utcnow()))
            seen_at = dt_util.utcnow()
            if self.change_log.update(data, seen_at, rooms):
                for event in self.change_log.events:
                    if event["t"] == seen_at.isoformat():
                        async_note_change(self.hass, self, event, data)
            if self.filter_log.update(data.get("LaufzeitFilter"), seen_at):
                async_note(self.hass, self, "filter", hours=self.filter_log.events[-1]["hours"])
            if self.water_log.update(data, seen_at, max(MAX_GAP_SECONDS, 3 * interval), price) and not (charge := self.water_log.events[-1])["cut"]:
                async_note(self.hass, self, "water", **{k: charge[k] for k in ("from", "to", "start", "end")}, rod=charge["rod"] > 0)
            self.run_profile.update(data, dt_util.now(), max(MAX_GAP_SECONDS, 3 * interval))
            # the unit's settings once a week by themselves - not while holiday or party mode or a savings test have changed them
            backup = getattr(self, "settings_backup", None)
            holiday, party, trial = getattr(self, "holiday", None), getattr(self, "party", None), getattr(self, "trial", None)
            if backup is not None and not later and not (trial is not None and trial.holds) and not (holiday is not None and holiday.active) and not (party is not None and party.active) \
                    and not (self.quick.running if hasattr(self, "quick") else None):
                backup.maybe_auto(self.usual(data), rooms, dt_util.utcnow())
            if later:  # compared with the settings from before a break only once the schedule is there too
                data["EinstellungenNachAusfall"] = 1.0 if self.outage.found else 0.0
            elif backup is not None:
                data.update(self._outage(data, rooms, interval))
            data.update(self.outdoor_check.update(data, self.weather_temperature(data), dt_util.now()))
            if (counts := self.link_counts) is not None:
                self.link.update(*counts, dt_util.utcnow(), count=getattr(self.api, "resend", True))
            faulty = fault_open(self.fault_log.events)
            self.fault_log.update(dt_util.utcnow(), self.faults(data), active_faults(data), [n for n in t300_faults(data) if n != "filter"])
            if faulty != (now_faulty := fault_open(self.fault_log.events)):
                async_note(self.hass, self, "fault_on" if now_faulty else "fault_off")
            risk = self.mold_vent and not self.held and bool(self.mold.at_risk())
            if risk != (self.mold_raised is not None) and not self._mold_busy and not self.read_only and self._may_retry:
                self.hass.async_create_task(self._mold_fans(dict(data), risk))
            if not self.read_only and "Intensivlueftung" in data:
                quick = getattr(self, "quick", None)
                taken = (party is not None and party.active) or "Intensivlueftung" in ((quick.running if quick is not None else None) or {}).get("set", {})
                air = self.mold_air.update(dt_util.now(), risk=risk, eco=data.get("Betriebsart") == MODE_COMFORT, boost=bool(data["Intensivlueftung"]),
                                           taken=taken, duration=data.get("IntensivlueftungsDauer"))
                if air is not None:
                    self.hass.async_create_task(self._mold_boost(air))
            if self.limits_outside(data) and not self._limit_busy and not self.read_only and not self.held:
                self.hass.async_create_task(self._limits_back(dict(data)))
            self._save_soon()
            if self.trace.update(data, dt_util.now()):
                self._trace_dirty = True
                self._save_soon()
            if not self._rooms_logged:
                self._rooms_logged = True
                # shows which rooms the unit reports (helps when rooms are missing or too many)
                _LOGGER.info(
                    "Proxon rooms: connected=%s names=%s",
                    {k: data.get(k) for k in sorted(data) if k.endswith("Verbunden") or k.startswith("NBEverbunden")},
                    {k: data.get(k) for k in sorted(data) if k.endswith("name")},
                )
            self.last_success = dt_util.utcnow()
            if self.config_entry is not None:
                note_reachable(self.hass, self.config_entry, self.last_success)
            return {**data, **self._written_since(since)}  # the watches above may have written already
        except AuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except ProxonError as err:
            self._schedule_read_at = None  # read the schedule again once the unit answers (it may have changed meanwhile)
            if self.config_entry is not None:  # an hour without an answer: a notice under Repairs with what to check
                note_reachable(self.hass, self.config_entry, dt_util.utcnow(), str(err))
            raise UpdateFailed(str(err)) from err

    def _outage(self, data: dict, rooms: list[int], interval: float) -> dict[str, Any]:
        """Settings that differ after a break; the settings from before it kept as a snapshot (outage.py)."""
        backup = self.settings_backup
        now = dt_util.utcnow()
        if self._demo_outage and (snap := take_settings(data, rooms, now - timedelta(minutes=40), "last")) is not None:
            from .demo import demo_before_outage

            self._demo_outage = False
            self.outage.last, self.outage.last_t = demo_before_outage(snap), now - timedelta(minutes=40)
        if (before := self.outage.update(data, rooms, now, interval)) is not None:
            backup.add(before)
        found = self.outage.found
        self.outage_changes = self.outage.changes(backup.get(found["snapshot"]) if found else None, data)
        return {"EinstellungenNachAusfall": 1.0 if self.outage_changes else 0.0}

    def weather_temperature(self, data: dict) -> float | None:
        """The weather service's temperature now (°C) for the outdoor sensor check; None without one or when it is old."""
        if self.entry.unique_id == "demo":  # the demo: as the unit's sensor (its past days show sun on the sensor)
            fresh = data.get("T3Frischluft")
            return float(fresh) if isinstance(fresh, (int, float)) else None
        outlook = getattr(self, "outlook", None)
        entity = outlook.weather_entity() if outlook is not None else None
        state = self.hass.states.get(entity) if entity else None
        if state is None:
            return None
        temp = state.attributes.get("temperature")
        seen = getattr(state, "last_reported", None) or state.last_updated
        if not isinstance(temp, (int, float)) or isinstance(temp, bool) or dt_util.utcnow() - seen > WEATHER_MAX_AGE:
            return None
        unit = state.attributes.get("temperature_unit") or UnitOfTemperature.CELSIUS
        try:
            return float(TemperatureConverter.convert(float(temp), unit, UnitOfTemperature.CELSIUS))
        except (HomeAssistantError, ValueError):
            return None

    def water_full(self, data: dict[str, Any], now: datetime) -> dict[str, Any]:
        """When the hot water is probably full, while the heat pump or the immersion heater heats it: the rise of the
        temperature that stops the heating (see below) over the last minutes, carried on to the target. Nothing while it isn't heated, not rising, or
        too little seen yet - `self.water_info` says which (shown by the sensor "Hot water full at"). A short pause of the
        relay (up to WATER_PAUSE) keeps what was seen; a longer one starts again.

        While the heat pump loads but the middle doesn't rise (yet) - after a lot of hot water was drawn, cold water came in
        at the bottom and the middle still falls while the bottom warms up -, the time comes from how fast this unit's tank
        has been loading before (the average of middle and bottom; learned from earlier heatings), marked as estimated.

        Which temperature has to reach the target: the one seen at the target when the heat pump stopped before (learned),
        until then the warmer of middle and bottom - units differ (the heat pump stops when the middle or the bottom gets there).
        """
        heating = bool(data.get("T300RelaisKompressor")) or bool(data.get("T300RelaisHeizstab"))
        mid, bottom = data.get("WarmwasserIstTemperatur"), data.get("WarmwasserUntenTemperatur")
        heater_only = bool(data.get("T300RelaisHeizstab")) and not data.get("T300RelaisKompressor")
        target = data.get("Soll-E-Heizstab-Temperatur" if heater_only else "SollWassertemperatur")
        target = float(target) if isinstance(target, (int, float)) else None
        low = float(bottom) if isinstance(bottom, (int, float)) else None
        avg = (float(mid) + low) / 2 if isinstance(mid, (int, float)) and low is not None else None
        if not isinstance(mid, (int, float)):
            self.water_info = {"reason": "no_value"}
            return {}
        if not heating:
            self._learn_water_sensor()
            if self._water_rise and now - self._water_rise[-1][0] > WATER_PAUSE:
                self._water_rise.clear()
                self._water_avg.clear()
                self._water_low.clear()
            self.water_info = {"reason": "not_heating", "samples": len(self._water_rise)}
            return {}
        self._water_rise.append((now, float(mid)))
        if avg is not None and low is not None:
            self._water_avg.append((now, avg))
            self._water_low.append((now, low))
        self._water_last = (float(mid), low, target) if low is not None and target is not None and not heater_only else None
        lead = "mid"
        if low is not None and not heater_only:
            learned_sensor = self.water_learned.get("sensor")
            lead = ("bottom" if learned_sensor == 1 else "mid") if learned_sensor is not None else ("bottom" if low > float(mid) else "mid")
        lead_now = low if lead == "bottom" and low is not None else float(mid)
        when, info = water_full_estimate(list(self._water_low if lead == "bottom" else self._water_rise), target, now)
        info["sensor"] = lead
        if heater_only or avg is None or target is None:
            self.water_info = info
            return {"WarmwasserVollUm": when} if when else {}
        if info["reason"] == "ok":  # loading as usual: how fast the average rises now is what this unit does
            slope = _slope([(t, v) for t, v in self._water_avg if now - t <= WATER_RISE_LOOK])
            if slope is not None and WATER_LEARN_LIMITS["rate"][0] <= slope <= WATER_LEARN_LIMITS["rate"][1]:
                self.water_learned["rate"] = round(0.7 * self.water_learned["rate"] + 0.3 * slope, 7)
        elif info["reason"] == "reached":  # full: how far the average is below the target then (the bottom lags behind)
            lag = target - avg
            if WATER_LEARN_LIMITS["lag"][0] <= lag <= WATER_LEARN_LIMITS["lag"][1]:
                self.water_learned["lag"] = round(0.7 * self.water_learned["lag"] + 0.3 * lag, 2)
        elif info["reason"] in ("too_short", "not_rising"):
            # the tank's average must come up to where it stands when full, and the middle at least to its target
            need = max(target - self.water_learned["lag"] - avg, target - lead_now)
            if need > 0:
                eta = need / self.water_learned["rate"]
                if eta <= 12 * 3600:
                    self.water_info = {**info, "reason": "learned", "estimated": True,
                                       "learned_rise_per_min": round(self.water_learned["rate"] * 60, 3)}
                    return {"WarmwasserVollUm": now + timedelta(seconds=eta)}
        self.water_info = info
        return {"WarmwasserVollUm": when} if when else {}

    def water_full_steady(self, raw: dict[str, Any], now: datetime) -> dict[str, Any]:
        """The time of `water_full` as shown: the middle of what it said over the last WATER_SMOOTH (one reading off, e.g.
        while a tap runs, doesn't move it), rounded to WATER_ROUND, and only after it has said something for WATER_STEADY
        without a gap (no time that flashes up once). Nothing as soon as it says nothing."""
        when = raw.get("WarmwasserVollUm")
        if not isinstance(when, datetime):
            self._water_eta.clear()
            self._water_eta_since = None
            return {}
        if self._water_eta_since is None:
            self._water_eta_since = now
        self._water_eta.append((now, when))
        while now - self._water_eta[0][0] > WATER_SMOOTH:
            self._water_eta.popleft()
        if now - self._water_eta_since < WATER_STEADY:
            self.water_info = {**self.water_info, "settling": True}
            return {}
        mid = median(w.timestamp() for _, w in self._water_eta)
        shown = round(mid / WATER_ROUND) * WATER_ROUND
        if shown < now.timestamp():  # rounded into the past shortly before full: the next step instead
            shown = math.ceil(mid / WATER_ROUND) * WATER_ROUND
        return {"WarmwasserVollUm": datetime.fromtimestamp(shown, tz=when.tzinfo or UTC)}

    def _learn_water_sensor(self) -> None:
        """The heat pump just stopped: if exactly one of middle and bottom was at its target, that one stops it on this unit."""
        if self._water_last is None:
            return
        mid, bottom, target = self._water_last
        self._water_last = None
        at_mid, at_bottom = mid >= target - WATER_AT_TARGET, bottom >= target - WATER_AT_TARGET
        if at_mid != at_bottom:
            self.water_learned["sensor"] = 1.0 if at_bottom else 0.0

    def water_power(self, data: dict[str, Any]) -> dict[str, float]:
        """Power of the hot-water module, estimated: its rated power while its compressor / heater runs (the unit doesn't
        measure it). Only with the hot-water module."""
        if "T300Betriebsart" not in data or "T300RelaisKompressor" not in data:
            return {}
        rated = self.water_rated_power()
        return {"LeistungWarmwasserWP": rated["LeistungWarmwasserWP"] if data.get("T300RelaisKompressor") else 0.0,
                "LeistungHeizstab": rated["LeistungHeizstab"] if data.get("T300RelaisHeizstab") else 0.0}

    def water_rated_power(self) -> dict[str, float]:
        """Rated power (W) of the hot-water heat pump and the immersion heater: the datasheet's, or as set in the options."""
        options = self.config_entry.options if self.config_entry else {}
        return {"LeistungWarmwasserWP": float(options.get(CONF_WATER_PUMP_POWER, DEFAULT_WATER_PUMP_POWER)),
                "LeistungHeizstab": float(options.get(CONF_WATER_HEATER_POWER, DEFAULT_WATER_HEATER_POWER))}

    def faults(self, values: dict | None = None) -> dict[str, int]:
        """Fault words that count as a fault (key -> 16-bit word): the ones the unit reports now, else the last ones it
        reported, for FAULT_HOLD after that. The fault sensor, the repair notice and the panel all use this. `values`: a
        reading not yet handed out (while it is being read), else the last one."""
        now, current = dt_util.utcnow(), active_faults(self.data or {} if values is None else values)
        if current:
            if self.last_fault is None or self.last_fault[1] != current:
                _LOGGER.warning("The unit reports a fault: %s", ", ".join(f"{k} = 0x{v:04X}" for k, v in current.items()))
            self.last_fault = (now, current)
            return current
        if self.last_fault is not None and now - self.last_fault[0] < FAULT_HOLD:
            return self.last_fault[1]
        if self.last_fault is not None:
            _LOGGER.info("The unit has reported no fault for %s minutes", int(FAULT_HOLD.total_seconds() // 60))
            self.last_fault = None
        return {}

    @property
    def read_only(self) -> bool:
        """Read-only mode (option): values are read as usual, but nothing is written to the unit."""
        return bool(self.entry.options.get(CONF_READ_ONLY))

    @property
    def held(self) -> bool:
        """All automatic functions held for a while (pause.py)."""
        pause = getattr(self, "pause", None)
        return bool(pause is not None and pause.active)

    @property
    def _may_retry(self) -> bool:
        return self._retry_at is None or dt_util.utcnow() >= self._retry_at

    def _keep_auto(self) -> None:
        """What the mould or the window watch has changed is kept on disk right away: after a restart it still goes back."""
        self._runtime_store.async_delay_save(self._runtime_dump, 1)

    def usual(self, data: dict[str, Any]) -> dict[str, Any]:
        """A reading with the values from before, where an automatic function has changed them for the moment (heater on for the
        boost, fans up for night cooling ...): these are the household's own settings."""
        out = dict(data)

        def put(key: str, was_set: float | None, before: float | None) -> None:
            now = out.get(key)
            if before is not None and isinstance(now, (int, float)) and (was_set is None or abs(float(now) - was_set) < 0.05):
                out[key] = before
        if (comfort := getattr(self, "comfort", None)) is not None:
            boost, cooling = comfort.boost.state, comfort.cooling.state
            for key, was_set in boost.raised.items():
                put(key, was_set, boost.saved.get(key))
            if boost.active:
                put("E-Heizstab", 1, 0)
            if self.mold_raised:
                put("Luefterstufe", self.mold_raised[1], self.mold_raised[0])
            if cooling.mode:
                put("Luefterstufe", None, cooling.saved_level)
            if comfort.pvcool.state.active:
                put("GlobalKuehlungFreigabe", 1, 0)
        if (energy := getattr(self, "energy", None)) is not None:
            if energy.state.active:
                put("SollWassertemperatur", float(energy.settings.store_temp), energy.state.saved_target)
            if (legionella := energy.legionella.state).active:
                put("Soll-E-Heizstab-Temperatur", 60.0, legionella.saved_heater_target)
                if not legionella.saved_heater_on:
                    put("E-Heizstab", 1, 0)
        for n in self._window_locked:
            put(f"NBE{n}PTC", 0, 1)
        if self.cool_paused_at is not None:
            put("GlobalKuehlungFreigabe", 0, 1)
        return out

    async def _cool_protect(self, data: dict) -> None:
        """Cooling near the dew point and the protection on: the cooling off; back on after COOL_PAUSE (it pauses again if it
        is still too close then). Switched on meanwhile by somebody, or the protection off: not paused any more."""
        now, on = dt_util.utcnow(), bool(data.get("GlobalKuehlungFreigabe"))
        paused = self.cool_paused_at
        if paused is not None and on:  # switched on again meanwhile
            self.cool_paused_at = None
            return
        want_pause = self.cool_guard and self.cool_dew.risk and on and paused is None
        want_back = paused is not None and (not self.cool_guard or now - paused >= COOL_PAUSE) and not on
        if not (want_pause or want_back):
            return
        self._cool_busy = True
        try:
            await self.async_write("GlobalKuehlungFreigabe", 0 if want_pause else 1)
            self.cool_paused_at = now if want_pause else None
        except HomeAssistantError as err:
            _LOGGER.warning("Cooling near the dew point: switching the cooling %s failed: %s", "off" if want_pause else "on", err)
        finally:
            self._cool_busy = False

    async def _mold_fans(self, data: dict, risk: bool) -> None:
        """A room at risk of mould (and the automation on): the fans one level up, as long as the unit takes a level by hand
        (summer or winter mode, no boost ventilation); back to the level before once no room is at risk - unless the level was
        changed meanwhile."""
        self._mold_busy = True
        try:
            level, mode = data.get("Luefterstufe"), data.get("Betriebsart")
            if risk and self.mold_raised is None:
                if isinstance(level, (int, float)) and 1 <= level < 4 and mode in (MODE_SUMMER, MODE_WINTER) \
                        and not data.get("Intensivlueftung"):
                    await self.async_write("Luefterstufe", float(level) + 1)
                    self.mold_raised = (int(level), int(level) + 1)
                    self._keep_auto()
                    self._note_mold()
            elif not risk and self.mold_raised is not None:
                before, raised = self.mold_raised
                if level == raised:
                    await self.async_write("Luefterstufe", float(before))
                self.mold_raised = None
                self._keep_auto()
        except HomeAssistantError as err:
            self._retry_at = dt_util.utcnow() + RETRY
            _LOGGER.warning("Mould watch: fan level not changed: %s", err)
        finally:
            self._mold_busy = False

    def _note_mold(self) -> None:
        """In "Activity" once a day: in ECO Comfort the bursts come every hour."""
        if self._mold_noted != (today := dt_util.now().date()):
            self._mold_noted = today
            async_note(self.hass, self, "mold", rooms=[room(self.data or {}, n) for n in self.mold.at_risk()])

    async def _mold_boost(self, on: bool) -> None:
        """Starts or ends a burst of boost ventilation against mould (mold_air.py)."""
        try:
            await self.async_write("Intensivlueftung", 1 if on else 0)
            if on:
                self._note_mold()
        except HomeAssistantError as err:
            if on:
                self.mold_air.started = None  # tried again with the next burst
            _LOGGER.warning("Mould watch: boost ventilation not switched %s: %s", "on" if on else "off", err)

    async def _window_heaters(self, data: dict) -> None:
        """While a window is open, the room's heating panel is locked (if wished); it is released again when the window
        closes - only the rooms locked here, and only if nobody released or locked it in between."""
        self._window_busy = True
        try:
            for n in range(ROOM_COUNT):
                key = f"NBE{n}PTC"
                if key not in data:
                    continue
                open_now = self.window_lock and not self.held and self.windows.is_open(n)
                if open_now and data.get(key) and n not in self._window_locked:
                    await self.async_write(key, 0.0)
                    self._window_locked.add(n)
                    self._keep_auto()
                elif not open_now and n in self._window_locked:
                    if not data.get(key) and not self.holiday.active:  # holiday mode releases it at its end
                        await self.async_write(key, 1.0)
                    self._window_locked.discard(n)
                    self._keep_auto()
        except HomeAssistantError as err:
            self._retry_at = dt_util.utcnow() + RETRY
            _LOGGER.warning("Window: heating panel not switched: %s", err)
        finally:
            self._window_busy = False

    async def async_write(self, key: str, value: float) -> None:
        """Write a value and read it back from the unit. What the unit really reports is what is shown afterwards;
        if it did not take over the value, the change is reported as failed. While the unit reports a fault, only harmless
        changes are written (switching off, ventilation level, room temperatures). In read-only mode nothing is written.
        Every write of the integration (entities, actions, holiday mode, managers) goes through here."""
        if self.read_only:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="write_blocked_read_only", translation_placeholders={"name": key}
            )
        faults = active_faults(self.data or {})
        if faults and not allowed_during_fault(key, value):
            self._write_failed(key, value, "fault")
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="write_blocked_fault",
                translation_placeholders={"name": key, "words": ", ".join(f"{k} = 0x{v:04X}" for k, v in faults.items())},
            )
        self.change_log.wrote([key], dt_util.utcnow())  # already now: a reading that comes in meanwhile may show it
        try:
            got = await self.hass.async_add_executor_job(self.api.write, key, value)
        except WriteNotAccepted as err:
            self._write_failed(key, value, "not_accepted", err.got)
            if err.values:  # show what the unit really holds
                self._remember_written(err.values)
                self.async_set_updated_data({**(self.data or {}), **err.values})
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="write_not_accepted",
                translation_placeholders={"name": err.key or key, "wanted": f"{err.wanted:g}", "actual": "?" if err.got is None else f"{err.got:g}"},
            ) from err
        except ProxonError as err:
            self._write_failed(key, value, "no_connection")
            raise HomeAssistantError(f"Proxon: {err}") from err
        self._remember_written(got)
        self.change_log.wrote([key, *got], dt_util.utcnow())
        self.async_set_updated_data({**(self.data or {}), **got})
        await self.async_request_refresh()

    def _write_failed(self, key: str, value: float, reason: str, got: float | None = None) -> None:
        self.write_errors += 1
        self.last_write_error = {"time": dt_util.utcnow(), "name": key, "wanted": value, "got": got, "reason": reason}
        self.async_update_listeners()

    def _remember_written(self, values: dict) -> None:
        self._writes += 1
        self._written.update({k: (self._writes, v) for k, v in values.items()})
        self._remember_schedule(values)

    def _written_since(self, since: int) -> dict[str, Any]:
        """What was written after the first `since` writes: a reading that began before is older and must not undo it."""
        return {k: v for k, (n, v) in self._written.items() if n > since}

    def _remember_schedule(self, values: dict) -> None:
        self._schedule.update({k: v for k, v in values.items() if k in SCHEDULE_KEYS})


# The heat pump warms the middle of the tank slowly - on a real unit about 0.03 K a minute (5 K in 3 hours, in steps of
# 0.1 K) - so the rise is taken over a long stretch, and a slow one still counts.
WATER_RISE_MIN = timedelta(minutes=15)  # look at least this long before saying anything
WATER_RISE_LOOK = timedelta(minutes=60)  # and at most at this much of the heating
WATER_RISE_SLOWEST = 0.01 / 60  # K a second: slower than this isn't rising


WATER_PAUSE = timedelta(minutes=10)  # the relay off for longer than this: a new heating
# what 'full at about' shows: the middle of its times over the last 10 minutes, rounded to 5 minutes, once it has given one
# for 2 minutes without a gap (the idea of the proxon-hesp-homeassistant project's end of heating)
WATER_SMOOTH = timedelta(minutes=10)
WATER_STEADY = timedelta(minutes=2)
WATER_ROUND = 300  # seconds
# the tank's average (middle and bottom) while the heat pump loads: on a real unit 300 l rise about 0.025 K a minute (5 K in
# 3.5 hours, about 0.5 kW of heat), and when the middle reaches its target the bottom is about 4 K below it (average 2 K)
WATER_AVG_RATE = 0.025 / 60  # K a second, until this unit's own is learned
WATER_AVG_LAG = 2.0
WATER_LEARN_LIMITS = {"rate": (0.005 / 60, 0.3 / 60), "lag": (0.0, 10.0), "sensor": (0.0, 1.0)}
WATER_AT_TARGET = 0.3  # K: this close below the target counts as there when the heat pump stops
WATER_STORE_KEY = "_water"  # kept with the runtime counters
COMFORT_STORE_KEY = "_comfort"  # comfort per room and day
COOL_STORE_KEY = "_cool_paused"  # since when the dew point protection pauses the cooling
AUTO_STORE_KEY = "auto_changed"  # level raised, panels locked
RETRY = timedelta(minutes=5)  # after a write of the mould or the window watch that failed
FILTER_LOG_STORE_KEY = "_filters"  # every filter change
WATER_LOG_STORE_KEY = "_water_log"  # every heating of the hot-water tank
RUN_PROFILE_STORE_KEY = "_run_profile"  # how the heat pump runs by outdoor temperature
LINK_STORE_KEY = "_link"  # requests in the home network per hour
DROPS_STORE_KEY = "_drops"  # readings there without an answer
READ_AGAIN_SECONDS = 4
OUTAGE_STORE_KEY = "_outage"  # the settings of the last reading and a break found after it
OUTDOOR_STORE_KEY = "_outdoor"  # the outdoor sensor's hourly differences to the weather
WEATHER_MAX_AGE = timedelta(hours=3)  # an older weather value is not compared
CHANGE_LOG_STORE_KEY = "_changes"  # who changed what at the unit
FAULT_LOG_STORE_KEY = "_faults"  # the unit's faults over time
ROOM_ETA_STORE_KEY = "_room_eta"  # how fast each room warms up (K an hour, learned)
HEAT_STORE_KEY = "_heat"  # today's heat, kept with the runtime counters


def _slope(samples: list[tuple[datetime, float]]) -> float | None:
    """Rise per second of a straight line through the samples ((time, value), oldest first), None with fewer than 3 or
    no time between them."""
    if len(samples) < 3:
        return None
    t0 = samples[0][0]
    xs = [(t - t0).total_seconds() for t, _ in samples]
    ys = [v for _, v in samples]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / den if den else None


def water_full_at(samples: list[tuple[datetime, float]], target: float | None, now: datetime) -> datetime | None:
    """When the middle temperature reaches `target` (see water_full_estimate)."""
    return water_full_estimate(samples, target, now)[0]


def water_full_estimate(samples: list[tuple[datetime, float]], target: float | None, now: datetime) -> tuple[datetime | None, dict]:
    """When the middle temperature reaches `target`, from its rise in `samples` ((time, degrees), oldest first): a straight
    line through the last WATER_RISE_LOOK of them. None while it isn't rising, it is already there, or too little is seen;
    the dict says why and what was seen (reason, minutes, samples, rise in K a minute)."""
    recent = [(t, v) for t, v in samples if now - t <= WATER_RISE_LOOK]
    info: dict = {"samples": len(recent), "minutes": round((recent[-1][0] - recent[0][0]).total_seconds() / 60) if recent else 0, "target": target}
    if target is None:
        return None, {**info, "reason": "no_target"}
    if len(recent) < 3 or recent[-1][0] - recent[0][0] < WATER_RISE_MIN:
        return None, {**info, "reason": "too_short"}
    if recent[-1][1] >= target:
        return None, {**info, "reason": "reached"}
    t0 = recent[0][0]
    xs = [(t - t0).total_seconds() for t, _ in recent]
    ys = [v for _, v in recent]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / den if den else 0.0  # K per second
    info["rise_per_min"] = round(slope * 60, 3)
    if slope <= WATER_RISE_SLOWEST:
        return None, {**info, "reason": "not_rising"}
    eta = (target - ys[-1]) / slope
    if eta > 12 * 3600:
        return None, {**info, "reason": "too_far"}
    return now + timedelta(seconds=eta), {**info, "reason": "ok"}
