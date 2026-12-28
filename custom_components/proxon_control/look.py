"""The look of the page "Proxon" (relief, control desk, tile wall the relief's colour and the tile wall's layout, size and accent), chosen on the
page itself under Settings → Look. Kept in the entry's options like before (only what differs from the default); changing
it reloads nothing: the open page shows it at once, every page opened later starts with it."""
from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
import voluptuous as vol

from .const import (
    CONF_PANEL_LOOK,
    CONF_RELIEF_ACCENT,
    CONF_ROOMS_SIZE,
    CONF_TILES_ACCENT,
    CONF_TILES_LAYOUT,
    CONF_TILES_SIZE,
    DEFAULT_PANEL_LOOK,
    DEFAULT_RELIEF_ACCENT,
    DEFAULT_ROOMS_SIZE,
    DOMAIN,
    PANEL_LOOKS,
    RELIEF_ACCENTS,
    RETIRED_LOOKS,
    ROOMS_SIZES,
    TILES_ACCENTS,
    TILES_DEFAULTS,
    TILES_LAYOUTS,
    TILES_SIZES,
)

COMMAND = f"{DOMAIN}/look"
CHOICES = {CONF_PANEL_LOOK: PANEL_LOOKS, CONF_RELIEF_ACCENT: RELIEF_ACCENTS, CONF_ROOMS_SIZE: ROOMS_SIZES,
           CONF_TILES_LAYOUT: TILES_LAYOUTS, CONF_TILES_SIZE: TILES_SIZES, CONF_TILES_ACCENT: TILES_ACCENTS}
# the command's fields: as the page names them ("look"), the others as stored
FIELDS = {"look": CONF_PANEL_LOOK, CONF_RELIEF_ACCENT: CONF_RELIEF_ACCENT, CONF_ROOMS_SIZE: CONF_ROOMS_SIZE,
          CONF_TILES_LAYOUT: CONF_TILES_LAYOUT, CONF_TILES_SIZE: CONF_TILES_SIZE, CONF_TILES_ACCENT: CONF_TILES_ACCENT}
DEFAULTS = {CONF_PANEL_LOOK: DEFAULT_PANEL_LOOK, CONF_RELIEF_ACCENT: DEFAULT_RELIEF_ACCENT, CONF_ROOMS_SIZE: DEFAULT_ROOMS_SIZE, **TILES_DEFAULTS}
# a page still open from an older version may send a look that was replaced since: it gets the look that replaced it
SCHEMA: dict[Any, Any] = {vol.Required("type"): COMMAND, vol.Optional("entry_id"): str, **{
    vol.Optional(f): vol.In([*CHOICES[k], *RETIRED_LOOKS]) if k == CONF_PANEL_LOOK else vol.In(CHOICES[k]) for f, k in FIELDS.items()}}


def look_options(options: dict[str, Any], changes: dict[str, str]) -> dict[str, Any]:
    """The entry's options with the look changed: a value equal to its default is left out (as the options dialog did)."""
    out = dict(options)
    for key, value in changes.items():
        if value == DEFAULTS[key]:
            out.pop(key, None)
        else:
            out[key] = value
    return out


@callback
def async_setup_look(hass: HomeAssistant) -> None:
    """Register the command once per run of Home Assistant."""
    websocket_api.async_register_command(hass, ws_set_look)


@websocket_api.require_admin
@websocket_api.websocket_command(SCHEMA)
@websocket_api.async_response
async def ws_set_look(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Change the look (admins only: it applies to everyone's page). Answers with the page's new look."""
    from .panel import async_update_look, look_config  # noqa: PLC0415 - panel imports the dashboard parts

    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if "entry_id" in msg:
        entries = [e for e in entries if e.entry_id == msg["entry_id"]]
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "Proxon Control is not loaded")
        return
    entry = entries[0]
    changes = {k: RETIRED_LOOKS.get(msg[f], msg[f]) if k == CONF_PANEL_LOOK else msg[f] for f, k in FIELDS.items() if f in msg}
    options = look_options(dict(entry.options), changes)
    if options != dict(entry.options):
        hass.config_entries.async_update_entry(entry, options=options)
        async_update_look(hass, entry)  # the page carries the new look the next time it is opened, for everyone
    connection.send_result(msg["id"], look_config(entry))
