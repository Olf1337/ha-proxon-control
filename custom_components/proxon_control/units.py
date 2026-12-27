"""Several units in one Home Assistant (a granny flat, a semi-detached house): what each is called, where its page is, and which
one is meant when nobody says so.

The first unit has no name of its own: it is "Proxon", with the page /proxon, as when it is the only one. Every further unit
gets a name when it is set up; its devices, its page, the notices and the spoken sentences carry it.
"""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import SIGNAL_CONFIG_ENTRY_CHANGED, ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util import slugify

from .const import CONF_CONNECTION, CONF_DEVICE_ID, CONF_UNIT_NAME, CONNECTION_BRIDGE, CONNECTION_DEMO, DEMO_NAME, DOMAIN

PANEL_PATH = "proxon"


def unit_name(entry: ConfigEntry) -> str:
    """The appliance's device name, the start of every entity id: \"Proxon\", or \"Proxon Demo\" for the simulated unit; a further
    unit has the name it was given (see units.py)."""
    if name := entry.data.get(CONF_UNIT_NAME):
        return str(name)
    return DEMO_NAME if entry.data.get(CONF_CONNECTION) == CONNECTION_DEMO else "Proxon"


def unit_entries(hass: HomeAssistant) -> list[ConfigEntry]:
    """The units set up and switched on, loaded or not, in the order they were added."""
    return hass.config_entries.async_entries(DOMAIN, include_ignore=False, include_disabled=False)


def several(hass: HomeAssistant) -> bool:
    return len(unit_entries(hass)) > 1


def main_unit(hass: HomeAssistant) -> ConfigEntry | None:
    """The unit meant when none is named: the first one without a name of its own, else the first."""
    entries = unit_entries(hass)
    return next((e for e in entries if not e.data.get(CONF_UNIT_NAME)), entries[0] if entries else None)


def is_main(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    main = main_unit(hass)
    return main is None or main.entry_id == entry.entry_id


def path_of(name: str) -> str:
    """The address of a named unit's page ("Einliegerwohnung" -> proxon-einliegerwohnung)."""
    slug = slugify(name, separator="-").removeprefix(PANEL_PATH).strip("-")
    return f"{PANEL_PATH}-{slug or '2'}"


def page_path(hass: HomeAssistant, entry: ConfigEntry) -> str:
    """Where a unit's page is. It stays the same whatever happens to the other units."""
    if name := entry.data.get(CONF_UNIT_NAME):
        return path_of(name)
    # two without a name: only from before 2.0, when a second unit could be added without being asked for one
    unnamed = [e.entry_id for e in hass.config_entries.async_entries(DOMAIN) if not e.data.get(CONF_UNIT_NAME)]
    return PANEL_PATH if unnamed[:1] in ([entry.entry_id], []) else f"{PANEL_PATH}-{entry.entry_id[-6:].lower()}"


def renamed_device(hass: HomeAssistant, entry: ConfigEntry) -> str | None:
    """The name given to the unit's device by hand."""
    own = (DOMAIN, entry.unique_id or entry.entry_id)
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    return next((d.name_by_user for d in devices if own in d.identifiers and d.name_by_user), None)


def usual_title(entry: ConfigEntry) -> str:
    """The title an entry gets when it is set up."""
    if name := entry.data.get(CONF_UNIT_NAME):
        return str(name)
    connection = entry.data.get(CONF_CONNECTION)
    if connection == CONNECTION_DEMO:
        return DEMO_NAME
    return "Proxon (Bridge)" if connection == CONNECTION_BRIDGE else f"Proxon {entry.data.get(CONF_DEVICE_ID, '')}".strip()


def unit_title(hass: HomeAssistant, entry: ConfigEntry) -> str:
    """What the unit is called in the sidebar, in notices and in spoken sentences: the entry's title once it was renamed (in the
    list of integrations or under "Configure"), else its device's name given by hand, else its first name. The only unit
    without a name of its own is simply "Proxon"."""
    named = entry.data.get(CONF_UNIT_NAME)
    if named or several(hass):
        if entry.title and entry.title != usual_title(entry):
            return entry.title
        if by_hand := renamed_device(hass, entry):
            return by_hand
    if named:
        return unit_name(entry)
    return "Proxon" if page_path(hass, entry) == PANEL_PATH else entry.title


@callback
def async_watch_name(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """A unit renamed in Home Assistant: loaded again, so its page, notices and sentences have the new name at once."""
    shown = unit_title(hass, entry)

    @callback
    def check(*_: Any) -> None:
        nonlocal shown
        if (now := unit_title(hass, entry)) != shown:
            shown = now
            hass.config_entries.async_schedule_reload(entry.entry_id)

    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_CONFIG_ENTRY_CHANGED, check))
    entry.async_on_unload(hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, check))


def with_unit(hass: HomeAssistant, entry: ConfigEntry, text: str) -> str:
    """A notice's title, with the unit's name where there are several."""
    return f"{text} ({unit_title(hass, entry)})" if several(hass) else text


def cleaned(name: object) -> str:
    return " ".join(str(name or "").split())[:40].strip()


def _no_name(name: str) -> bool:
    return not slugify(name, separator="-") or slugify(name) == "unknown"


def title_error(hass: HomeAssistant, title: str, entry: ConfigEntry) -> str | None:
    """Why this unit can't be renamed to that: two units with one name could not be told apart, also when spoken."""
    if _no_name(title):
        return "name_missing"
    others = {slugify(unit_title(hass, e)) for e in unit_entries(hass) if e.entry_id != entry.entry_id}
    return "name_taken" if slugify(title) in others else None


def name_error(hass: HomeAssistant, name: str, entry: ConfigEntry | None = None) -> str | None:
    """Why a further unit can't be called that (`entry`: the one being set up again)."""
    if _no_name(name):
        return "name_missing"
    others = [e for e in hass.config_entries.async_entries(DOMAIN, include_ignore=False) if entry is None or e.entry_id != entry.entry_id]
    if any(slugify(name) in (slugify(unit_name(e)), slugify(unit_title(hass, e))) or page_path(hass, e) == path_of(name) for e in others):
        return "name_taken"
    # a page of something else at that address (a dashboard): registering ours would push it out
    if path_of(name) in hass.data.get("frontend_panels", {}) and (entry is None or page_path(hass, entry) != path_of(name)):
        return "name_taken"
    return None
