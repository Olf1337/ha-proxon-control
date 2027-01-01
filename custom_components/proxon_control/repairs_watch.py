"""Notices under Settings → Repairs: filter change due soon, a fault of the unit, and a unit clock that is off.

They appear and disappear by themselves with the unit's values; there is nothing to "fix" in Home Assistant.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN
from .panel_check import CHECK
from .registers import ROOM_COUNT, room_name_from_unit, t300_fault_texts, unit_filter_due
from .units import unit_title

# same limit as the binary sensor "Filter change soon" (30 days)
FILTER_WARN_HOURS = 30 * 24
# the overdue filter becomes an error in the last week before the unit switches itself off
FILTER_SHUTDOWN_ERROR_DAYS = 7
# the unit's clock can only be set at its control panel (not over the network, not in the app); the weekly schedule runs on it
CLOCK_WARN_MINUTES = 10
# a compressor starting this often a day is short-cycling (an inverter heat pump normally runs long and steadily)
CYCLING_STARTS_PER_DAY = 30
# the unit not answering this long (also while the integration keeps trying to start): a notice with what to check
UNREACHABLE_AFTER = timedelta(hours=1)
UNREACHABLE_KEY = f"{DOMAIN}_unreachable_since"  # in hass.data: kept across the retries of a setup that fails


def _issue_ids(entry: ConfigEntry) -> tuple[str, str, str, str, str]:
    return (f"filter_change_{entry.entry_id}", f"unit_fault_{entry.entry_id}", f"clock_drift_{entry.entry_id}",
            f"compressor_cycling_{entry.entry_id}", f"panel_not_warming_{entry.entry_id}")


def _fault_words(hass: HomeAssistant, data: dict, faults: dict[str, int]) -> str:
    words = ", ".join(f"{k} = 0x{v:04X}" for k, v in faults.items())
    if texts := t300_fault_texts(data, hass.config.language):
        hot_water = "Warmwasser-Modul" if (hass.config.language or "").startswith("de") else "hot-water module"
        words += f"; {hot_water}: " + ", ".join(texts)
    return words


@callback
def update_issues(hass: HomeAssistant, entry: ConfigEntry, data: dict | None) -> None:
    filter_id, fault_id, clock_id, cycling_id, panel_id = _issue_ids(entry)
    data = data or {}
    hours = data.get("FilterRestStunden")
    due = unit_filter_due(data)  # the unit's own reminder: due now, whatever the counted hours say
    if due or (isinstance(hours, (int, float)) and hours <= FILTER_WARN_HOURS):
        days = 0 if due or not isinstance(hours, (int, float)) else round(hours / 24)
        stop = data.get("FilterAbschaltungTage")
        if isinstance(stop, (int, float)):  # due: the unit switches itself off some weeks later
            ir.async_create_issue(
                hass, DOMAIN, filter_id, is_fixable=False, is_persistent=False,
                severity=ir.IssueSeverity.ERROR if stop <= FILTER_SHUTDOWN_ERROR_DAYS else ir.IssueSeverity.WARNING,
                translation_key="filter_overdue", translation_placeholders={"unit": unit_title(hass, entry), "days": str(int(stop))},
            )
        else:
            ir.async_create_issue(
                hass, DOMAIN, filter_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
                translation_key="filter_change", translation_placeholders={"unit": unit_title(hass, entry), "days": str(days)},
            )
    else:
        ir.async_delete_issue(hass, DOMAIN, filter_id)
    faults = entry.runtime_data.faults()
    if faults:
        ir.async_create_issue(
            hass, DOMAIN, fault_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.ERROR,
            translation_key="unit_fault",
            translation_placeholders={"unit": unit_title(hass, entry), "words": _fault_words(hass, data, faults)},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, fault_id)
    drift = data.get("UhrAbweichung")
    if isinstance(drift, (int, float)) and abs(drift) >= CLOCK_WARN_MINUTES:
        ir.async_create_issue(
            hass, DOMAIN, clock_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="clock_drift",
            translation_placeholders={"unit": unit_title(hass, entry), "minutes": str(abs(int(drift))), "direction": "+" if drift > 0 else "-"},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, clock_id)
    starts = data.get("KompressorStartsHeute")
    if isinstance(starts, (int, float)) and starts >= CYCLING_STARTS_PER_DAY:
        ir.async_create_issue(
            hass, DOMAIN, cycling_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="compressor_cycling", translation_placeholders={"unit": unit_title(hass, entry), "starts": str(int(starts))},
        )
    elif isinstance(starts, (int, float)):
        ir.async_delete_issue(hass, DOMAIN, cycling_id)
    # heating panels that heat for hours without their room getting warmer
    stuck = [room_name_from_unit(data, n) or f"#{n + 1}" for n in range(ROOM_COUNT) if data.get(f"NBE{n}HeiztNicht")]
    if stuck:
        ir.async_create_issue(
            hass, DOMAIN, panel_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="panel_not_warming", translation_placeholders={"unit": unit_title(hass, entry), "rooms": ", ".join(stuck), "hours": str(int(CHECK.total_seconds() // 3600))},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, panel_id)


@callback
def note_reachable(hass: HomeAssistant, entry: ConfigEntry, now: datetime, error: str | None = None) -> None:
    """After each reading: without an error the notice goes; with errors for UNREACHABLE_AFTER it comes, with the last error."""
    since: dict[str, datetime] = hass.data.setdefault(UNREACHABLE_KEY, {})
    issue_id = f"unreachable_{entry.entry_id}"
    if error is None:
        if since.pop(entry.entry_id, None) is not None:
            ir.async_delete_issue(hass, DOMAIN, issue_id)
        return
    first = since.setdefault(entry.entry_id, now)
    if now - first >= UNREACHABLE_AFTER:
        ir.async_create_issue(
            hass, DOMAIN, issue_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="unreachable",
            translation_placeholders={"unit": unit_title(hass, entry), "name": entry.title, "hours": str(int((now - first) / timedelta(hours=1))), "error": error[:300]},
        )


@callback
def remove_issues(hass: HomeAssistant, entry: ConfigEntry) -> None:
    for issue_id in (*_issue_ids(entry), f"unreachable_{entry.entry_id}", f"holiday_open_{entry.entry_id}"):
        ir.async_delete_issue(hass, DOMAIN, issue_id)
    hass.data.get(UNREACHABLE_KEY, {}).pop(entry.entry_id, None)
