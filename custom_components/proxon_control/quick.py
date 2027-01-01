"""Quick actions: buttons of one's own on the page, each setting a few things at once - e.g. "Cooking" (ventilation level 4
for 30 minutes) or "Sauna" (bathroom 24 °C for 2 hours). After its minutes (0: until ended by hand) each value goes back to
what it was before - unless it was changed meanwhile (then it stays as it is now). One runs at a time: starting another
ends the running one first. A running one is kept on disk and ends on time after a restart too.

What a step can set: the ventilation level, the boost ventilation, a room's target, the hot-water target and the
immersion heater. In ECO Comfort (and during boost) the unit chooses the level itself: there level 4 is done with the
boost ventilation, any other level is refused with a message. The unit ends the boost after its own duration: it is
started again while the action goes on, but not when somebody switched it off. The actions themselves are kept in the options (CONF_QUICK_ACTIONS); without any, one example.

On request a phone gets a message shortly before an action ends (its `notify`: a notify action of the companion app), with the
buttons "+15 min" and "End now". They count for this run only: tapped later, on an old message, they do nothing.

Each action has an id that stays when it is renamed or moved: its switch (switch.py) and what is built on that keep working.
"""
from __future__ import annotations

from datetime import datetime, timedelta
import logging
import re
import secrets
from typing import Any

from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .activity import async_note
from .boost_timer import BOOST, BoostTimer
from .change_log import differs
from .const import CONF_QUICK_ACTIONS, DOMAIN
from .registers import MODE_COMFORT, room_target, room_write
from .units import with_unit

_LOGGER = logging.getLogger(__name__)

MAX_ACTIONS = 8
MAX_STEPS = 6
MAX_MINUTES = 24 * 60
LEVEL = "Luefterstufe"
RETRY = timedelta(minutes=5)  # a value that could not be put back
BOOST_LEVEL = 4  # what the boost ventilation runs at
# what a step may set, and its range
ITEMS: dict[str, tuple[float, float]] = {
    "Luefterstufe": (1, 4), "Intensivlueftung": (0, 1), "SollWassertemperatur": (20, 55), "E-Heizstab": (0, 1),
}
ROOM = re.compile(r"^room(\d{1,2})$")
ROOM_RANGE = (10.0, 28.0)
EXTEND_MINUTES = 15
ACTION_ID = re.compile(r"^[a-z0-9]{1,12}$")
TELL_BEFORE = timedelta(minutes=3)
TARGET = re.compile(r"^[a-z0-9_]{1,100}$")
PHONE_EVENT = "mobile_app_notification_action"  # what the companion app fires when a message's button is tapped
TELL = {
    "de": {"title": "{name} endet gleich", "text": "Ende um {time} Uhr, danach ist alles wieder wie vorher.", "more": "+15 min", "end": "Jetzt beenden"},
    "en": {"title": "{name} is about to end", "text": "Ends at {time}, then everything goes back to how it was.", "more": "+15 min", "end": "End now"},
}
EXAMPLE: list[dict[str, Any]] = [{"id": "a1", "name": "Kochen", "minutes": 30, "steps": [{"item": "Luefterstufe", "value": 4}]}]


def with_ids(actions: list[dict[str, Any]], before: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Every action with an id of its own. One without: that of the action of the same name in `before`, else a new one (never
    one used earlier: Home Assistant would give the new switch the old one's entity id). Saved before there were ids
    (`before` None): a1, a2 ... by their place, the same at every start until they are saved again."""
    used: set[str] = set()
    out = []
    for a in actions:
        i = a.get("id")
        ok = isinstance(i, str) and ACTION_ID.match(i) is not None and i not in used
        if ok:
            used.add(str(i))
        out.append({**a, "id": i if ok else None})
    same = {a["name"]: a["id"] for a in before or []}
    for n, a in enumerate(out):
        if a["id"] is None:
            i = f"a{n + 1}" if before is None else same.get(a["name"])
            while i is None or i in used:
                i = secrets.token_hex(4)
            used.add(i)
            a["id"] = i
    return out


def clean(actions: Any, before: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """The actions as given, checked: a name, 0-MAX_MINUTES minutes, 1-MAX_STEPS known steps within their range; with ids."""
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
        action = {"id": a.get("id"), "name": name, "minutes": minutes, "steps": good}
        if target := str(a.get("notify") or "").strip().removeprefix("notify."):
            if not TARGET.match(target):
                raise ValueError(f"action {name}: notify.{target[:100]} isn't a notify action")
            action["notify"] = target
        out.append(action)
    return with_ids(out, before or [])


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
        self._untell: CALLBACK_TYPE | None = None  # the message before the end
        self._unlisten: CALLBACK_TYPE | None = None
        self._unphone: CALLBACK_TYPE | None = None
        self._timer = BoostTimer()
        self._back: dict[str, dict[str, float]] = {}  # item -> set, to: values of an ended action the unit hasn't taken back yet
        self._back_at: datetime | None = None  # not tried again before
        self._back_busy = False

    @property
    def actions(self) -> list[dict[str, Any]]:
        entry = self.coordinator.config_entry
        stored = entry.options.get(CONF_QUICK_ACTIONS) if entry else None
        return with_ids(stored) if isinstance(stored, list) else EXAMPLE

    @property
    def running_id(self) -> str | None:
        """The running action's id (one started before there were ids: by its place)."""
        run, actions = self.running, self.actions
        if not run:
            return None
        if run.get("id"):
            return str(run["id"])
        index = run.get("index")
        return actions[index]["id"] if isinstance(index, int) and 0 <= index < len(actions) else None

    def index_of(self, action_id: str | None) -> int | None:
        return next((i for i, a in enumerate(self.actions) if a["id"] == action_id), None)

    def set_actions(self, actions: Any) -> None:
        try:
            cleaned = clean(actions, self.actions)
        except (ValueError, TypeError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="quick_invalid",
                                     translation_placeholders={"error": str(err)}) from err
        entry = self.coordinator.config_entry
        if entry:
            running = self.running_id
            self.hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_QUICK_ACTIONS: cleaned})
            if self.running and self.index_of(running) is None:  # deleted while it runs: nothing could end it any more
                self.hass.async_create_task(self.async_stop())
            else:
                self._schedule()  # its message may have been switched on or off
        self.coordinator.async_update_listeners()

    async def async_load(self) -> None:
        stored = await self._store.async_load() or {}
        run = stored.get("running") if isinstance(stored, dict) else None
        if isinstance(run, dict) and isinstance(run.get("set"), dict):
            self.running = run
            self._schedule()
        back = stored.get("back") if isinstance(stored, dict) else None
        if isinstance(back, dict):
            self._back = {k: v for k, v in back.items() if isinstance(v, dict) and all(isinstance(v.get(x), (int, float)) for x in ("set", "to"))}
        self._unlisten = self.coordinator.async_add_listener(self._updated)
        self._unphone = self.hass.bus.async_listen(PHONE_EVENT, self._tapped)

    @callback
    def _updated(self) -> None:
        self._keep_boost()
        if self._back and not self._back_busy and self.coordinator.last_update_success and not self.coordinator.read_only \
                and (self._back_at is None or dt_util.utcnow() >= self._back_at):
            self._back_busy = True
            self.hass.async_create_task(self._put_back())

    async def _put_back(self) -> None:
        """What an ended action changed goes back to what it was, unless it was changed meanwhile; what fails is kept for later."""
        self._back_busy = True
        try:
            for item, b in list(self._back.items()):
                now = current(dict(self.coordinator.data or {}), item)
                if now is not None and not differs(now, float(b["set"])):
                    try:
                        await self._write(item, float(b["to"]))
                    except (KeyError, HomeAssistantError) as err:
                        self._back_at = dt_util.utcnow() + RETRY if self.coordinator.last_update_success else None
                        _LOGGER.warning("Quick action: putting %s back failed, trying again: %s", item, err)
                        continue
                if self._back.get(item) is b:
                    del self._back[item]
        finally:
            self._back_busy = False
            self._save()

    @callback
    def _keep_boost(self) -> None:
        """Starts the running action's boost again when the unit ended it after its own duration."""
        run, data, now = self.running, self.coordinator.data or {}, dt_util.utcnow()
        if not run or run["set"].get(BOOST) != 1:
            self._timer.reset()
            return
        off = self._timer.update(data, now)
        until = dt_util.parse_datetime(run["until"]) if run.get("until") else None
        if off != "over" or (until and until - now < timedelta(minutes=1)):
            return  # it runs, somebody switched it off, or the action is about to end
        self.hass.async_create_task(self._boost_again())

    async def _boost_again(self) -> None:
        if not self.running:
            return
        try:
            await self.coordinator.async_write(BOOST, 1)
        except HomeAssistantError as err:
            _LOGGER.warning("Quick action %s: boost ventilation could not be started again: %s", (self.running or {}).get("name"), err)

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"running": self.running, "back": self._back}, 1)

    def _cancel(self) -> None:
        if self._unsub:
            self._unsub()
        if self._untell:
            self._untell()
        self._unsub = self._untell = None

    def _schedule(self) -> None:
        self._cancel()
        until = (self.running or {}).get("until")
        if until:
            now = dt_util.utcnow()
            when = max(dt_util.parse_datetime(until) or now, now + timedelta(seconds=1))
            self._unsub = async_track_point_in_utc_time(self.hass, self._ended, when)
            if self._target() and when - TELL_BEFORE > now:
                self._untell = async_track_point_in_utc_time(self.hass, self._tell, when - TELL_BEFORE)

    def _target(self) -> str | None:
        """Where the running action's message goes."""
        index = self.index_of(self.running_id)
        return self.actions[index].get("notify") if index is not None else None

    @callback
    def _tell(self, _now: datetime) -> None:
        self._untell = None
        run, target = self.running, self._target()
        end = dt_util.parse_datetime((run or {}).get("until") or "")
        if run is None or end is None or not target:
            return
        run["told"], run["token"] = target, run.get("token") or secrets.token_hex(4)
        self._save()
        t = TELL["de" if (self.hass.config.language or "").startswith("de") else "en"]
        self._send(target, {
            "title": with_unit(self.hass, self.coordinator.entry, t["title"].format(name=run["name"])), "message": t["text"].format(time=dt_util.as_local(end).strftime("%H:%M")),
            # ttl and priority: Android delivers it at once, also to a phone lying asleep
            "data": {"tag": self._tag, "ttl": 0, "priority": "high",
                     "actions": [{"action": f"PROXON_MORE_{run['token']}", "title": t["more"]}, {"action": f"PROXON_END_{run['token']}", "title": t["end"]}]}})

    @property
    def _tag(self) -> str:
        entry = self.coordinator.config_entry
        return f"proxon_quick_{entry.entry_id if entry else ''}"

    def _untold(self, run: dict[str, Any] | None) -> None:
        """Takes the message off the phone again: the action ended or got longer."""
        if run and (target := run.pop("told", None)):
            self._send(target, {"message": "clear_notification", "data": {"tag": self._tag}})

    def _send(self, target: str, data: dict[str, Any]) -> None:
        async def send() -> None:
            try:
                await self.hass.services.async_call("notify", target, data, blocking=True)
            except Exception as err:  # noqa: BLE001 - a phone that can't be reached must not disturb the action
                _LOGGER.warning("Quick action: no message to notify.%s: %s", target, err)
        self.hass.async_create_background_task(send(), f"{DOMAIN} quick action message")

    @callback
    def _tapped(self, event: Event) -> None:
        """A button of the message was tapped on the phone."""
        run, tapped = self.running, event.data.get("action")
        if not run or not run.get("token"):
            return
        if tapped == f"PROXON_MORE_{run['token']}":
            self.extend()
        elif tapped == f"PROXON_END_{run['token']}":
            self.hass.async_create_task(self.async_stop())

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
        for item in before:  # still waiting to go back: the value from before the other action
            if (b := self._back.pop(item, None)) is not None and before[item] is not None and not differs(before[item], float(b["set"])):
                before[item] = float(b["to"])
        if BOOST in before and self.coordinator.mold_air.started:
            before[BOOST] = 0.0  # only on for a short burst against mould: off afterwards
        self.running = {"id": action["id"], "name": action["name"], "index": index, "before": before, "set": {},
                        "until": (dt_util.utcnow() + timedelta(minutes=action["minutes"])).isoformat() if action["minutes"] else None}
        try:
            for st in steps:
                await self._write(st["item"], st["value"])
                self.running["set"][st["item"]] = st["value"]
        except HomeAssistantError:
            await self.async_stop()  # not started: what was already set goes back, nothing stays "running"
            raise
        self.running["noted"] = True
        async_note(self.hass, self.coordinator, "quick_on", name=action["name"])
        self._save()
        self._schedule()
        self.coordinator.async_update_listeners()

    async def async_run_id(self, action_id: str) -> None:
        """Starts the action with this id; one that runs already just goes on."""
        index = self.index_of(action_id)
        if index is None:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="quick_unknown", translation_placeholders={"n": action_id})
        if self.running_id != action_id:
            await self.async_run(index)

    @callback
    def extend(self, minutes: int = EXTEND_MINUTES) -> datetime:
        """The running action ends `minutes` later (at most MAX_MINUTES from now); its new end."""
        until = dt_util.parse_datetime((self.running or {}).get("until") or "")
        if self.running is None or until is None:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="quick_no_end")
        now = dt_util.utcnow()
        until = min(max(until, now) + timedelta(minutes=minutes), now + timedelta(minutes=MAX_MINUTES))
        self.running["until"] = until.isoformat()
        self._untold(self.running)
        self._save()
        self._schedule()
        self.coordinator.async_update_listeners()
        return until

    async def async_stop(self) -> None:
        """Ends the running action: each value back to what it was, unless it was changed meanwhile."""
        run, self.running = self.running, None
        self._cancel()
        self._untold(run)
        self._save()
        self.coordinator.async_update_listeners()
        if not run:
            return
        if run.get("noted"):
            async_note(self.hass, self.coordinator, "quick_off", name=run["name"])
        self._back.update({item: {"set": float(was_set), "to": float(run["before"][item])} for item, was_set in run["set"].items()
                           if run["before"].get(item) is not None})
        self._save()
        await self._put_back()

    def unload(self) -> None:
        self._cancel()
        for stop in (self._unlisten, self._unphone):
            if stop:
                stop()
        self._unlisten = self._unphone = None
