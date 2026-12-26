"""Quick actions: buttons of one's own on the page, each setting a few things at once - e.g. "Cooking" (ventilation level 4
for 30 minutes) or "Sauna" (bathroom 24 °C for 2 hours). After its minutes (0: until ended by hand) each value goes back to
what it was before - unless it was changed meanwhile (then it stays as it is now). One runs at a time: starting another
ends the running one first. A running one is kept on disk and ends on time after a restart too.

What a step can set: the ventilation level, the boost ventilation, a room's target, the hot-water target and the
immersion heater. In ECO Comfort (and during boost) the unit chooses the level itself: there level 4 is done with the
boost ventilation, any other level is refused with a message. The unit ends the boost after its own duration: it is
started again while the action goes on, but not when somebody switched it off. The actions themselves are kept in the options (CONF_QUICK_ACTIONS); without any, one example.
"""
from __future__ import annotations

from datetime import datetime, timedelta
import logging
import re
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .change_log import differs
from .const import CONF_QUICK_ACTIONS, DOMAIN
from .registers import MODE_COMFORT, room_target, room_write

_LOGGER = logging.getLogger(__name__)

MAX_ACTIONS = 8
MAX_STEPS = 6
MAX_MINUTES = 24 * 60
LEVEL, BOOST, BOOST_REST = "Luefterstufe", "Intensivlueftung", "IntensivlueftungsRestDauer"
BOOST_LEVEL = 4  # what the boost ventilation runs at
BOOST_MARGIN = timedelta(minutes=2)  # off this close to its expected end: its time was over, nobody switched it off
# what a step may set, and its range
ITEMS: dict[str, tuple[float, float]] = {
    "Luefterstufe": (1, 4), "Intensivlueftung": (0, 1), "SollWassertemperatur": (20, 55), "E-Heizstab": (0, 1),
}
ROOM = re.compile(r"^room(\d{1,2})$")
ROOM_RANGE = (10.0, 28.0)
EXAMPLE = [{"name": "Kochen", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}]}]


def clean(actions: Any) -> list[dict[str, Any]]:
    """The actions as given, checked: a name, 0-MAX_MINUTES minutes, 1-MAX_STEPS known steps within their range."""
    if not isinstance(actions, list) or len(actions) > MAX_ACTIONS:
        raise ValueError(f"at most {MAX_ACTIONS} actions")
    out = []
    for a in actions:
        name = str((a or {}).get("name", "")).strip()[:30]
        minutes = int((a or {}).get("minutes", 0))
        steps = (a or {}).get("steps") or []
        if not name or not 0 <= minutes <= MAX_MINUTES or not isinstance(steps, list) or not 1 <= len(steps) <= MAX_STEPS:
            raise ValueError(f"action {name or '?'}: a name, 0-{MAX_MINUTES} minutes and 1-{MAX_STEPS} steps")
        good = []
        for st in steps:
            item, value = str((st or {}).get("item", "")), float((st or {}).get("value", "nan"))
            limits = ROOM_RANGE if ROOM.match(item) else ITEMS.get(item)
            if limits is None or not limits[0] <= value <= limits[1]:  # also a missing value (nan)
                raise ValueError(f"action {name}: {item} = {value:g} isn't possible")
            good.append({"item": item, "value": value})
        out.append({"name": name, "minutes": minutes, "steps": good})
    return out


def current(values: dict, item: str) -> float | None:
    if (m := ROOM.match(item)) is not None:
        t = room_target(values, int(m.group(1)))
    else:
        t = values.get(item)
    return float(t) if isinstance(t, (int, float)) else None


class QuickActions:
    def __init__(self, hass: HomeAssistant, coordinator: Any, entry_id: str) -> None:
        self.hass, self.coordinator = hass, coordinator
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.quick_{entry_id}")
        self.running: dict[str, Any] | None = None  # name, until (ISO or None), before {item: value}, set {item: value}
        self._unsub: CALLBACK_TYPE | None = None
        self._unlisten: CALLBACK_TYPE | None = None
        self._rest: float | None = None  # the boost's remaining minutes as last reported, and when it ends by them
        self._boost_end: datetime | None = None

    @property
    def actions(self) -> list[dict[str, Any]]:
        entry = self.coordinator.config_entry
        stored = entry.options.get(CONF_QUICK_ACTIONS) if entry else None
        return stored if isinstance(stored, list) else EXAMPLE

    def set_actions(self, actions: Any) -> None:
        try:
            cleaned = clean(actions)
        except (ValueError, TypeError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="quick_invalid",
                                     translation_placeholders={"error": str(err)}) from err
        entry = self.coordinator.config_entry
        if entry:
            self.hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_QUICK_ACTIONS: cleaned})
        self.coordinator.async_update_listeners()

    async def async_load(self) -> None:
        stored = await self._store.async_load() or {}
        run = stored.get("running") if isinstance(stored, dict) else None
        if isinstance(run, dict) and isinstance(run.get("set"), dict):
            self.running = run
            self._schedule()
        self._unlisten = self.coordinator.async_add_listener(self._keep_boost)

    @callback
    def _keep_boost(self) -> None:
        """Starts the running action's boost again when the unit ended it after its own duration."""
        run, data, now = self.running, self.coordinator.data or {}, dt_util.utcnow()
        if not run or run["set"].get(BOOST) != 1:
            self._rest = self._boost_end = None
            return
        if data.get(BOOST):
            rest = data.get(BOOST_REST)
            if isinstance(rest, (int, float)) and rest > 0 and rest != self._rest:
                self._rest, self._boost_end = rest, now + timedelta(minutes=float(rest))
            return
        end, self._rest, self._boost_end = self._boost_end, None, None
        until = dt_util.parse_datetime(run["until"]) if run.get("until") else None
        if end is None or now < end - BOOST_MARGIN or (until and until - now < timedelta(minutes=1)):
            return  # switched off by somebody, or the action is about to end
        self.hass.async_create_task(self._boost_again())

    async def _boost_again(self) -> None:
        if not self.running:
            return
        try:
            await self.coordinator.async_write(BOOST, 1)
        except HomeAssistantError as err:
            _LOGGER.warning("Quick action %s: boost ventilation could not be started again: %s", (self.running or {}).get("name"), err)

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"running": self.running}, 1)

    def _schedule(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
        until = (self.running or {}).get("until")
        if until:
            when = max(dt_util.parse_datetime(until) or dt_util.utcnow(), dt_util.utcnow() + timedelta(seconds=1))
            self._unsub = async_track_point_in_utc_time(self.hass, self._ended, when)

    @callback
    def _ended(self, _now: datetime) -> None:
        self._unsub = None
        self.hass.async_create_task(self.async_stop())

    async def _write(self, item: str, value: float) -> None:
        c = self.coordinator
        if (m := ROOM.match(item)) is not None:
            for key, v in room_write(c.data or {}, int(m.group(1)), value):
                await c.async_write(key, v)
        else:
            await c.async_write(item, value)

    def _steps(self, steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """The steps as they work now. While the unit chooses the level itself (ECO Comfort, boost), level 4 becomes the boost
        and another level is refused - it would show as running without any effect. The boost counts as it will be then: the
        action's own step, else as before a running action, which ends first."""
        wanted = {st["item"]: st["value"] for st in steps}
        if LEVEL not in wanted:
            return steps
        data, run = self.coordinator.data or {}, self.running or {}
        boost = data.get(BOOST)
        if BOOST in wanted:
            boost = wanted[BOOST]
        elif BOOST in run.get("set", {}):
            boost = run["before"].get(BOOST)
        if not boost and int(data.get("Betriebsart", -1)) != MODE_COMFORT:
            return steps
        if wanted[LEVEL] != BOOST_LEVEL or BOOST not in data or wanted.get(BOOST) == 0:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="level_locked")
        return [st for st in steps if st["item"] not in (LEVEL, BOOST)] + [{"item": BOOST, "value": 1.0}]

    async def async_run(self, index: int) -> None:
        actions = self.actions
        if not 0 <= index < len(actions):
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="quick_unknown", translation_placeholders={"n": str(index + 1)})
        action = actions[index]
        steps = self._steps(action["steps"])
        if self.running:
            await self.async_stop()
        values = dict(self.coordinator.data or {})
        before = {st["item"]: current(values, st["item"]) for st in steps}
        if BOOST in before and self.coordinator.mold_air.started:
            before[BOOST] = 0.0  # only on for a short burst against mould: off afterwards
        self.running = {"name": action["name"], "index": index, "before": before, "set": {},
                        "until": (dt_util.utcnow() + timedelta(minutes=action["minutes"])).isoformat() if action["minutes"] else None}
        try:
            for st in steps:
                await self._write(st["item"], st["value"])
                self.running["set"][st["item"]] = st["value"]
        except HomeAssistantError:
            await self.async_stop()  # not started: what was already set goes back, nothing stays "running"
            raise
        self._save()
        self._schedule()
        self.coordinator.async_update_listeners()

    async def async_stop(self) -> None:
        """Ends the running action: each value back to what it was, unless it was changed meanwhile."""
        run, self.running = self.running, None
        if self._unsub:
            self._unsub()
            self._unsub = None
        self._save()
        self.coordinator.async_update_listeners()
        if not run:
            return
        values = dict(self.coordinator.data or {})
        for item, was_set in run["set"].items():
            old, now = run["before"].get(item), current(values, item)
            if old is None or now is None or differs(now, float(was_set)):
                continue  # gone or changed meanwhile: stays
            try:
                await self._write(item, float(old))
            except HomeAssistantError as err:
                _LOGGER.warning("Quick action %s: putting %s back failed: %s", run.get("name"), item, err)

    def unload(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
        if self._unlisten:
            self._unlisten()
            self._unlisten = None
