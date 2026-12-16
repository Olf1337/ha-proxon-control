"""The dashboards stored in Home Assistant, to find one made by the ready-made dashboard of versions before 2.0 (its
address was /proxon-dashboard, for a second unit /proxon-dashboard-xxxxxx). Reached through the collection behind the
frontend's "create dashboard" command (Home Assistant has no interface for integrations to list dashboards).
"""
from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

CREATE_COMMAND = "lovelace/dashboards/create"
DASHBOARD_URL = "proxon-dashboard"


def _dashboards_collection(hass: HomeAssistant) -> Any:
    """The collection behind the frontend's "create dashboard", found through its websocket command (or None)."""
    handlers = hass.data.get("websocket_api") or {}
    handler = (handlers.get(CREATE_COMMAND) or (None,))[0]
    for _ in range(10):  # the command is the collection's method inside a few decorators
        if handler is None or hasattr(handler, "__self__"):
            break
        handler = getattr(handler, "__wrapped__", None)
    return getattr(getattr(handler, "__self__", None), "storage_collection", None)


def stored_url_paths(hass: HomeAssistant) -> list[str]:
    """The addresses of the dashboards made in the user interface (empty when they can't be read)."""
    collection = _dashboards_collection(hass)
    return [str(item.get("url_path")) for item in dict(getattr(collection, "data", {}) or {}).values()] if collection else []
