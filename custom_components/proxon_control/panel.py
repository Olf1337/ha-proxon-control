"""The "Proxon" page in the sidebar: our own interface (frontend/proxon-panel.js), drawn in the browser from the live
entities, with the unit's air paths, hot water and every room. Also the card "Proxon" for one's own dashboards
(frontend/proxon-card.js), which reads its entity IDs from this page's configuration. Registered when the integration starts, refreshed on every
start (entity IDs and rooms may have changed), removed when the unit's entry goes away. Every unit has a page of its own
(units.py: its name and address).

The page gets as its configuration the entity IDs of this unit (by their unique-id suffix, like the ready-made dashboard)
and its rooms with their floor; all values come live from Home Assistant, and everything it changes goes through the
normal actions of these entities.
"""
from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import (
    CONF_CO2_SENSOR,
    CONF_CONNECTION,
    CONF_FIXED_PRICE,
    CONF_PANEL_LOOK,
    CONF_RELIEF_ACCENT,
    CONF_ROOMS_SIZE,
    CONF_SHOWER_FLOW,
    CONF_SHOWER_TEMP,
    CONNECTION_DEMO,
    DEFAULT_PANEL_LOOK,
    DEFAULT_RELIEF_ACCENT,
    DEFAULT_ROOMS_SIZE,
    DEFAULT_SHOWER_FLOW,
    DEFAULT_SHOWER_TEMP,
    DOMAIN,
    RETIRED_LOOKS,
    TILES_DEFAULTS,
)
from .entity import entity_ids, house_rooms, room_floors
from .registers import T300_FAULT_TEXT
from .units import page_path, renamed_device, unit_name, unit_title

_LOGGER = logging.getLogger(__name__)

STATIC_URL = "/proxon_control_static"
COMPONENT = "proxon-panel"
CARD = "proxon-card"  # the card for one's own dashboards, loaded on every page
OLD_ROOM_CARD = "proxon-room-card"
OTHER_DOMAIN = "proxon"  # HA Proxon FWT 2.0 Modbus
FRONTEND_DIR = Path(__file__).parent / "frontend"
_PAGES = f"{DOMAIN}_panel_pages"  # in hass.data: entry id -> the address of its page
_STATIC = f"{DOMAIN}_panel_static"
_CARD = f"{DOMAIN}_card_js"


def look_config(entry: ConfigEntry) -> dict[str, Any]:
    """The page's look: relief, control desk or tile wall, the relief's colour and the tile wall's layout, tile size and accent colour."""
    return {
        "look": RETIRED_LOOKS.get(look := entry.options.get(CONF_PANEL_LOOK, DEFAULT_PANEL_LOOK), look),
        "accent": entry.options.get(CONF_RELIEF_ACCENT, DEFAULT_RELIEF_ACCENT),
        "rooms_size": entry.options.get(CONF_ROOMS_SIZE, DEFAULT_ROOMS_SIZE),
        "tiles": {k.removeprefix("tiles_"): entry.options.get(k, v) for k, v in TILES_DEFAULTS.items()},
    }


def panel_config(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    coordinator = getattr(entry, "runtime_data", None)
    data: dict = getattr(coordinator, "data", None) or {}
    rooms = house_rooms(data)
    floors = room_floors(entry.options, data, rooms)
    entities = entity_ids(hass, entry)
    # a unit without a CO₂ sensor (it reports 0 ppm): the house's own one, if chosen, stands in its place on the page and the cards
    if data and not data.get("CurrentCO2"):
        entities.pop("CurrentCO2", None)  # left over from a sensor the unit once had
    co2 = None if "CurrentCO2" in entities else entry.options.get(CONF_CO2_SENSOR)
    if co2:
        entities["CurrentCO2"] = co2
    return {
        "entry_id": entry.entry_id,  # which unit the page's actions and the cards mean
        "unit": unit_title(hass, entry),
        "name": unit_name(entry),  # what the names of its entities start with (or the device's name given by hand)
        "device_name": renamed_device(hass, entry),
        "demo": entry.data.get(CONF_CONNECTION) == CONNECTION_DEMO,  # the simulated unit: the page says so
        "entities": entities,
        "co2_sensor": co2,  # not the unit's: the page only shows it
        "rooms": [{"n": i, "floor": f} for i, f in zip(rooms, floors)],
        "device_id": getattr(coordinator, "device_id", None),  # for "open the device in Home Assistant"
        # a fixed tariff (ct/kWh): the costs of every period are worked out from the consumption (the cost sensors only count
        # from when a price was set)
        "price": entry.options.get(CONF_FIXED_PRICE),
        **look_config(entry),
        "static": STATIC_URL,  # the page's own files (the tile wall's font)
        # how a shower is counted (°C, l/min): the page says it next to the shower supply
        "shower": {"temp": entry.options.get(CONF_SHOWER_TEMP, DEFAULT_SHOWER_TEMP), "flow": entry.options.get(CONF_SHOWER_FLOW, DEFAULT_SHOWER_FLOW)},
        # the hot-water module's fault names in both languages: the page says them in the user's language
        "t300_faults": T300_FAULT_TEXT,
    }


async def async_register(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Show the unit's page in the sidebar (only where the web interface runs)."""
    if "frontend" not in hass.config.components or hass.http is None:
        return
    from homeassistant.components import frontend, panel_custom

    if not hass.data.get(_STATIC):  # a static path can be registered only once per run of Home Assistant
        await _async_serve_files(hass)
        hass.data[_STATIC] = True
    version = (await async_get_integration(hass, DOMAIN)).version
    # the script's address carries a fingerprint of its content: after an update the browser loads the new script instead
    # of one it kept (the version alone isn't enough when files change without a new version, or a cache holds on)
    fingerprint = await hass.async_add_executor_job(_fingerprint)
    if not hass.data.get(_CARD):  # the dashboard card: one extra script for every page (once per run of Home Assistant)
        card = await hass.async_add_executor_job(_fingerprint, CARD)
        frontend.add_extra_js_url(hass, f"{STATIC_URL}/{CARD}.js?v={version}-{card}")
        # the room card's old name, unless the integration "proxon" (Modbus) is there: its own card has that name, first come wins
        if not any(e.disabled_by is None for e in hass.config_entries.async_entries(OTHER_DOMAIN)):
            frontend.add_extra_js_url(hass, f"{STATIC_URL}/{OLD_ROOM_CARD}.js?v={version}")
        hass.data[_CARD] = True
    path = page_path(hass, entry)
    if (before := hass.data.get(_PAGES, {}).get(entry.entry_id)) and before != path:
        frontend.async_remove_panel(hass, before, warn_if_unknown=False)
    frontend.async_remove_panel(hass, path, warn_if_unknown=False)
    await panel_custom.async_register_panel(
        hass, frontend_url_path=path, webcomponent_name=COMPONENT, sidebar_title=unit_title(hass, entry),
        sidebar_icon="mdi:home-thermometer-outline", module_url=f"{STATIC_URL}/{COMPONENT}.js?v={version}-{fingerprint}",
        config={**panel_config(hass, entry), "version": version, "build": f"{version}-{fingerprint}"}, require_admin=False, handle_safe_area=True,
    )
    hass.data.setdefault(_PAGES, {})[entry.entry_id] = path
    async_dashboard_notice(hass)


def async_update_look(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """A new look chosen on the page: the registered page carries it from now on (the next time it is opened). Changed in
    place - registering the page again would make the open page start over; the open page shows the new look itself."""
    path = hass.data.get(_PAGES, {}).get(entry.entry_id)
    panel = (hass.data.get("frontend_panels") or {}).get(path)  # the frontend's registered pages (frontend.DATA_PANELS)
    if panel is not None and isinstance(getattr(panel, "config", None), dict):
        panel.config.update(look_config(entry))


DEPRECATED_ISSUE = "dashboard_deprecated"


def async_dashboard_notice(hass: HomeAssistant) -> None:
    """The ready-made dashboard was removed in 2.0 (the page "Proxon" replaces it): a dashboard made by an earlier version
    is no longer updated - a notice under Repairs while one exists, gone when it was deleted."""
    from homeassistant.helpers import issue_registry as ir

    from .dashboard_store import DASHBOARD_URL, stored_url_paths

    urls = [u for u in stored_url_paths(hass) if u == DASHBOARD_URL or u.startswith(f"{DASHBOARD_URL}-")]
    if urls:
        ir.async_create_issue(hass, DOMAIN, DEPRECATED_ISSUE, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
                              translation_key=DEPRECATED_ISSUE, translation_placeholders={"url": f"/{urls[0]}"},
                              learn_more_url="https://github.com/Olf1337/ha-proxon-control#die-seite-proxon")
    else:
        ir.async_delete_issue(hass, DOMAIN, DEPRECATED_ISSUE)


def _fingerprint(name: str = COMPONENT) -> str:
    return hashlib.sha256((FRONTEND_DIR / f"{name}.js").read_bytes()).hexdigest()[:10]


async def _async_serve_files(hass: HomeAssistant) -> None:
    """The page's script, served by Home Assistant's web server."""
    from homeassistant.components.http import StaticPathConfig

    await hass.http.async_register_static_paths([StaticPathConfig(STATIC_URL, str(FRONTEND_DIR), cache_headers=False)])


def async_unregister(hass: HomeAssistant, entry: ConfigEntry) -> None:
    path = hass.data.get(_PAGES, {}).pop(entry.entry_id, None)
    if path and "frontend" in hass.config.components:
        from homeassistant.components import frontend

        frontend.async_remove_panel(hass, path, warn_if_unknown=False)
