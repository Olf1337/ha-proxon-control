"""What the unit and the integration did, for Home Assistant's "Activity": a quick action, party or holiday mode begins or ends,
the hot water was heated, a filter was changed, a fault came or went, the mould watch airs the house, somebody changed a
setting at the unit or in the app. (What Home Assistant itself changes shows there anyway, as the entities' new states.)

Each is one event on the bus, `proxon_control_activity`; its sentence is made when it is shown (logbook.py), in Home
Assistant's language of that moment. The event carries the unit's device, so it shows on the device's page too.
"""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .registers import room_name_from_unit

if TYPE_CHECKING:
    from .coordinator import ProxonCoordinator

EVENT_ACTIVITY = f"{DOMAIN}_activity"

ICONS = {
    "quick_on": "mdi:gesture-tap-button", "quick_off": "mdi:gesture-tap-button", "party_on": "mdi:party-popper", "party_off": "mdi:party-popper",
    "holiday_on": "mdi:bag-suitcase", "holiday_off": "mdi:bag-suitcase", "water": "mdi:water-boiler", "filter": "mdi:air-filter",
    "fault_on": "mdi:alert", "fault_off": "mdi:check-circle", "mold": "mdi:fan-plus", "changed": "mdi:tune",
    "pause_on": "mdi:pause-circle", "pause_off": "mdi:play-circle",
}
TEXT: dict[str, dict[str, str]] = {
    "de": {
        "quick_on": "Schnellaktion „{name}“ gestartet", "quick_off": "Schnellaktion „{name}“ beendet",
        "party_on": "Partymodus gestartet", "party_off": "Partymodus beendet",
        "pause_on": "Automatiken pausiert", "pause_until": "Automatiken pausiert bis {until}", "pause_off": "Automatiken laufen weiter",
        "holiday_on": "Urlaubsmodus gestartet", "holiday_off": "Urlaubsmodus beendet",
        "water": "Warmwasser geladen, {a} auf {b} °C in {t}", "water_rod": "Warmwasser geladen, {a} auf {b} °C in {t}, mit Heizstab",
        "filter": "Filter gewechselt, nach {n} Betriebsstunden",
        "fault_on": "Störung", "fault_off": "Störung vorbei",
        "mold": "Schimmel-Wächter lüftet mehr: {rooms}",
        "changed": "{item}: {a} auf {b} geändert, am Gerät oder in der App", "changed_only": "{item} geändert, am Gerät oder in der App",
        "room": "{room} Soll", "on": "an", "off": "aus", "min": "{n} min", "h": "{h} h {n} min",
    },
    "en": {
        "quick_on": "Quick action \"{name}\" started", "quick_off": "Quick action \"{name}\" ended",
        "party_on": "Party mode started", "party_off": "Party mode ended",
        "pause_on": "Automations paused", "pause_until": "Automations paused until {until}", "pause_off": "Automations running again",
        "holiday_on": "Holiday mode started", "holiday_off": "Holiday mode ended",
        "water": "Hot water heated, {a} to {b} °C in {t}", "water_rod": "Hot water heated, {a} to {b} °C in {t}, with the immersion heater",
        "filter": "Filter changed, after {n} running hours",
        "fault_on": "Fault", "fault_off": "Fault gone",
        "mold": "Mould watch airs more: {rooms}",
        "changed": "{item}: changed from {a} to {b}, at the unit or in the app", "changed_only": "{item} changed, at the unit or in the app",
        "room": "{room} target", "on": "on", "off": "off", "min": "{n} min", "h": "{h} h {n} min",
    },
}
# the settings of the change log (change_log.py): name and unit, the unit "" for an on/off setting
ITEMS: dict[str, dict[str, tuple[str, str | None]]] = {
    "de": {
        "Betriebsart": ("Betriebsart", None), "Luefterstufe": ("Lüftungsstufe", None), "Intensivlueftung": ("Intensivlüftung", ""),
        "SollWassertemperatur": ("Warmwasser Soll", " °C"), "T300Betriebsart": ("Warmwasser-Wärmepumpe", ""), "E-Heizstab": ("Heizstab", ""),
        "Soll-E-Heizstab-Temperatur": ("Heizstab bis", " °C"), "GlobalKuehlungFreigabe": ("Kühlung", ""), "Legionellenfunktion": ("Legionellenschaltung", ""),
        "NachtabsenkungAktiv": ("Nachtabsenkung", ""), "NachtabsenkungTemperatur": ("Nachtabsenkung auf", " °C"),
        "ZeitprogrammAktiv": ("Wochenprogramm der Lüftung", ""), "BypassMinFrischluft": ("Bypass, Mindest-Frischluft", " °C"),
        "GrenzwertCO2": ("CO₂-Grenze", " ppm"), "GrenzwertFeuchte": ("Feuchte-Grenze", " %"), "T300DisplayStandby": ("Display aus nach", " min"),
        "schedule": ("Zeiten im Wochenprogramm der Lüftung", None),
    },
    "en": {
        "Betriebsart": ("Operating mode", None), "Luefterstufe": ("Ventilation level", None), "Intensivlueftung": ("Boost ventilation", ""),
        "SollWassertemperatur": ("Hot water target", " °C"), "T300Betriebsart": ("Hot water heat pump", ""), "E-Heizstab": ("Immersion heater", ""),
        "Soll-E-Heizstab-Temperatur": ("Immersion heater up to", " °C"), "GlobalKuehlungFreigabe": ("Cooling", ""), "Legionellenfunktion": ("Legionella function", ""),
        "NachtabsenkungAktiv": ("Night setback", ""), "NachtabsenkungTemperatur": ("Night setback to", " °C"),
        "ZeitprogrammAktiv": ("Ventilation schedule", ""), "BypassMinFrischluft": ("Bypass, lowest fresh air", " °C"),
        "GrenzwertCO2": ("CO₂ limit", " ppm"), "GrenzwertFeuchte": ("Humidity limit", " %"), "T300DisplayStandby": ("Display off after", " min"),
        "schedule": ("Times in the ventilation schedule", None),
    },
}
MODES = {
    "de": {"off": "Aus", "summer": "Sommerbetrieb", "winter": "Winterbetrieb", "eco_comfort": "ECO Komfortbetrieb", "stove": "Ofenbetrieb", "holiday": "Urlaubsbetrieb"},
    "en": {"off": "Off", "summer": "Summer", "winter": "Winter", "eco_comfort": "ECO Comfort", "stove": "Stove mode", "holiday": "Holiday"},
}


@callback
def async_note(hass: HomeAssistant, coordinator: ProxonCoordinator, kind: str, **details: Any) -> None:
    """One entry in Home Assistant's "Activity"."""
    entry = coordinator.entry
    device = next((d for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
                   if (DOMAIN, entry.unique_id or entry.entry_id) in d.identifiers), None)
    hass.bus.async_fire(EVENT_ACTIVITY, {"entry_id": entry.entry_id, **({"device_id": device.id} if device else {}), "kind": kind, **details})


def room(data: dict, n: int) -> str:
    return room_name_from_unit(data, n) or f"NBE{n}"


def fault_open(events: list[dict[str, Any]]) -> bool:
    return bool(events) and events[-1]["end"] is None


@callback
def async_note_change(hass: HomeAssistant, coordinator: ProxonCoordinator, event: dict[str, Any], data: dict) -> None:
    """A setting changed at the unit or in the app. A room by its name now, it may be called something else later."""
    if event["src"] != "other":
        return
    item = event["item"]
    named = {"room": room(data, int(item[4:]))} if item.startswith("room") else {}
    async_note(hass, coordinator, "changed", item=item, **named, **{"from": event["from"], "to": event["to"]})


def _minutes(start: Any, end: Any, t: dict[str, str]) -> str:
    n = round((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() / 60)
    return t["min"].format(n=n) if n < 60 else t["h"].format(h=n // 60, n=n % 60)


def _value(item: str, v: Any, lang: str) -> str:
    if item == "Betriebsart":
        return MODES[lang].get(v, str(v))
    unit = " °C" if item.startswith("room") else ITEMS[lang][item][1]
    if unit == "":
        return TEXT[lang]["on" if v else "off"]
    text = f"{float(v):.1f}".removesuffix(".0")
    return (text.replace(".", ",") if lang == "de" else text) + (unit or "")


def message(data: dict[str, Any], language: str | None) -> str:
    """The entry's sentence. An event this version doesn't know (or an incomplete one): its kind."""
    lang = "de" if (language or "").startswith("de") else "en"
    t, kind = TEXT[lang], str(data.get("kind"))
    try:
        if kind == "water":
            return t["water_rod" if data.get("rod") else "water"].format(a=round(data["from"]), b=round(data["to"]), t=_minutes(data["start"], data["end"], t))
        if kind == "filter":
            n = f"{round(data['hours']):,}"
            return t[kind].format(n=n.replace(",", ".") if lang == "de" else n)
        if kind == "pause_on" and data.get("until"):
            at = dt_util.as_local(datetime.fromisoformat(data["until"]))
            return t["pause_until"].format(until=at.strftime("%d.%m., %H:%M" if lang == "de" else "%b %d, %H:%M"))
        if kind == "mold":
            return t[kind].format(rooms=", ".join(data["rooms"]))
        if kind == "changed":
            item = data["item"]
            name = t["room"].format(room=data["room"]) if item.startswith("room") else ITEMS[lang][item][0]
            if data.get("from") is None or data.get("to") is None:
                return t["changed_only"].format(item=name)
            return t[kind].format(item=name, a=_value(item, data["from"], lang), b=_value(item, data["to"], lang))
        return t[kind].format(name=data.get("name", ""))
    except (KeyError, TypeError, ValueError):
        return kind
