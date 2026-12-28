"""Home Assistant's "Activity" shows the events of activity.py as sentences, under the unit's name."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.logbook import LOGBOOK_ENTRY_ICON, LOGBOOK_ENTRY_MESSAGE, LOGBOOK_ENTRY_NAME
from homeassistant.core import Event, HomeAssistant, callback

from .activity import EVENT_ACTIVITY, ICONS, message
from .const import DOMAIN
from .units import unit_title


@callback
def async_describe_events(hass: HomeAssistant, async_describe_event: Callable[[str, str, Callable[[Event], dict[str, Any]]], None]) -> None:

    @callback
    def describe(event: Event) -> dict[str, Any]:
        data = dict(event.data)
        entry = hass.config_entries.async_get_entry(str(data.get("entry_id")))
        return {LOGBOOK_ENTRY_NAME: unit_title(hass, entry) if entry else "Proxon", LOGBOOK_ENTRY_MESSAGE: message(data, hass.config.language),
                LOGBOOK_ENTRY_ICON: ICONS.get(str(data.get("kind")))}

    async_describe_event(DOMAIN, EVENT_ACTIVITY, describe)
