"""Assist (voice and chat in Home Assistant) understands questions about the unit and the fan level, without YAML.

Registered as sentence triggers of Home Assistant's own conversation agent (the same way an automation's "sentence"
trigger is), in German and English (the answer in the language of the question). The answers come from this unit's entities; the fan
level is set through its number entity. Should Home Assistant change that interface, Assist simply doesn't know these
sentences - nothing else depends on it.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable
import logging
import re
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_COMPONENT_LOADED
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.setup import ATTR_COMPONENT

from .dashboard import entity_ids

_LOGGER = logging.getLogger(__name__)

NUMBERS = {"eins": 1, "zwei": 2, "drei": 3, "vier": 4, "one": 1, "two": 2, "three": 3, "four": 4}

SENTENCES: dict[str, dict[str, list[str]]] = {
    "de": {
        "shower": ["wie lange kann ich [noch] duschen", "wie viel warmwasser (habe ich|ist da|ist noch da|haben wir)",
                   "reicht das warmwasser [zum duschen]", "wie warm ist das warmwasser"],
        "cop": ["wie war der cop [von] gestern", "wie (effizient|gut|sparsam) (lief|war) die (wärmepumpe|anlage|proxon) gestern"],
        "status": ["wie geht es der (proxon|lüftungsanlage|lüftung|anlage)", "(läuft|funktioniert) die (proxon|lüftungsanlage|lüftung|anlage) [richtig]",
                   "was macht die (proxon|lüftungsanlage|lüftung|anlage)"],
        "filter": ["wann muss [ich] [den|der] filter gewechselt werden", "wann (muss|ist) der filterwechsel [fällig]",
                   "wann muss ich [den] filter wechseln"],
        "level": ["(stelle|setze|schalte|stell|setz|schalt) [die] lüftung auf stufe {level}", "lüftung [auf] stufe {level}",
                  "lüfterstufe {level}"],
        "power": ["wie viel strom hat die (proxon|anlage|lüftungsanlage|wärmepumpe) heute (verbraucht|gebraucht)",
                  "stromverbrauch [der] (proxon|anlage) heute"],
        "week": ["wie viel strom (braucht|verbraucht) die (proxon|anlage|wärmepumpe) [in] (dieser|der nächsten|nächste|diese) woche",
                 "wie wird die nächste woche"],
        "party_on": ["(starte|start|beginne|aktiviere) [den] partymodus", "partymodus (an|ein|starten)", "(wir|ich) (feiern|feiere) [jetzt]"],
        "party_off": ["(beende|stoppe|stopp|deaktiviere) [den] partymodus", "partymodus (aus|beenden)"],
    },
    "en": {
        "shower": ["how long can I [still] shower", "how much hot water (do I have|is there|is left)", "is there enough hot water [for a shower]",
                   "how hot is the hot water"],
        "cop": ["what was [the] cop yesterday", "how (efficient|good) was the (heat pump|unit|proxon) yesterday"],
        "status": ["how is the (proxon|ventilation|unit) [doing]", "is the (proxon|ventilation|unit) (running|working) [properly]",
                   "what is the (proxon|ventilation|unit) doing"],
        "filter": ["when (do I have|does the filter need) to (change|be changed) [the filter]", "when is the filter change [due]",
                   "when do I change the filter"],
        "level": ["set [the] ventilation to level {level}", "ventilation [to] level {level}", "fan level {level}"],
        "power": ["how much (power|electricity) did the (proxon|unit|heat pump) use today", "(proxon|unit) power today"],
        "week": ["how much (power|electricity) will the (proxon|unit|heat pump) use (this|next) week", "how will next week be"],
        "party_on": ["(start|begin|activate) [the] party mode", "party mode on", "(we are|let's) party[ing]"],
        "party_off": ["(end|stop|deactivate) [the] party mode", "party mode off"],
    },
}

ANSWERS: dict[str, dict[str, str]] = {
    "de": {
        "shower": "Das Warmwasser hat {t} Grad und reicht für etwa {m} Minuten Duschen.", "shower_t": "Das Warmwasser hat {t} Grad.",
        "cop": "Gestern lag der COP bei {c}, mit {k} Kilowattstunden Wärme bei {o} Grad draußen.", "cop_none": "Für gestern habe ich noch keinen COP.",
        "ok": "Alles in Ordnung.", "fault": "Die Anlage meldet eine Störung.", "filter_soon": "Der Filter muss bald gewechselt werden.",
        "op": "Sie ist im {op}, Lüftungsstufe {l}.", "offline": "Die Anlage ist gerade nicht erreichbar.",
        "filter": "Der Filter muss in etwa {d} Tagen gewechselt werden.", "filter_due": "Der Filter muss jetzt gewechselt werden.",
        "level": "Die Lüftung läuft jetzt auf Stufe {l}.", "level_bad": "Die Stufe geht von 1 bis 4.",
        "level_locked": "Im Betrieb ECO Komfort und bei Intensivlüftung wählt die Anlage die Stufe selbst.",
        "power": "Heute bisher {k} Kilowattstunden Strom.", "week": "In den nächsten 7 Tagen etwa {k} Kilowattstunden Strom, am meisten am {d} mit {m} Kilowattstunden.",
        "week_none": "Für einen Ausblick fehlen mir noch Tage oder eine Wettervorhersage.", "none": "Den Wert habe ich gerade nicht.",
        "days": "Montag,Dienstag,Mittwoch,Donnerstag,Freitag,Samstag,Sonntag",
        "party_on": "Partymodus an: Intensivlüftung und alle Räume 1 Grad wärmer bis {t} Uhr.", "party_off": "Partymodus beendet, alles wieder wie vorher.",
        "party_none": "Der Partymodus ist gerade nicht an.",
    },
    "en": {
        "shower": "The hot water is at {t} degrees, enough for about {m} minutes of showering.", "shower_t": "The hot water is at {t} degrees.",
        "cop": "Yesterday the COP was {c}, with {k} kilowatt hours of heat at {o} degrees outside.", "cop_none": "I don't have a COP for yesterday yet.",
        "ok": "Everything is fine.", "fault": "The unit reports a fault.", "filter_soon": "The filters need changing soon.",
        "op": "It is in {op}, ventilation level {l}.", "offline": "The unit can't be reached right now.",
        "filter": "The filters need changing in about {d} days.", "filter_due": "The filters need changing now.",
        "level": "The ventilation is now at level {l}.", "level_bad": "The level goes from 1 to 4.",
        "level_locked": "In ECO comfort mode and during boost ventilation the unit chooses the level itself.",
        "power": "{k} kilowatt hours of power so far today.", "week": "About {k} kilowatt hours of power in the next 7 days, the most on {d} with {m} kilowatt hours.",
        "week_none": "For an outlook I still need more days or a weather forecast.", "none": "I don't have that value right now.",
        "days": "Monday,Tuesday,Wednesday,Thursday,Friday,Saturday,Sunday",
        "party_on": "Party mode on: boost ventilation and every room 1 degree warmer until {t}.", "party_off": "Party mode ended, everything back as before.",
        "party_none": "Party mode isn't on right now.",
    },
}

UNITS_TO_HOURS = {"s": 1 / 3600, "min": 1 / 60, "h": 1, "d": 24, "w": 168}


def parse_level(text: str) -> int | None:
    text = (text or "").strip().lower()
    if m := re.search(r"\d", text):
        return int(m.group())
    return NUMBERS.get(text)


class Assist:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, lang: str) -> None:
        self.hass, self.entry, self.lang = hass, entry, lang
        self.say = ANSWERS[lang]

    def _state(self, key: str) -> Any:
        eid = entity_ids(self.hass, self.entry).get(key)
        return self.hass.states.get(eid) if eid else None

    def _num(self, key: str) -> float | None:
        st = self._state(key)
        try:
            return float(st.state) if st else None
        except (TypeError, ValueError):
            return None

    def _fmt(self, v: float, d: int = 0) -> str:
        s = f"{v:.{d}f}"
        return s.replace(".", ",") if self.lang == "de" else s

    async def answer(self, kind: str, slots: dict[str, str]) -> str:
        return await getattr(self, f"_{kind}")(slots)

    async def _shower(self, _slots: dict) -> str:
        t, m = self._num("WarmwasserIstTemperatur"), self._num("WarmwasserDuschminuten")
        if t is None:
            return self.say["none"]
        return self.say["shower"].format(t=self._fmt(t), m=self._fmt(m)) if m is not None else self.say["shower_t"].format(t=self._fmt(t))

    async def _cop(self, _slots: dict) -> str:
        st = self._state("COPWaermepumpeHeute")
        days = (st.attributes.get("days") if st else None) or []
        last = days[-1] if days and isinstance(days[-1], dict) else None
        if not last or not isinstance(last.get("cop"), (int, float)):
            return self.say["cop_none"]
        return self.say["cop"].format(c=self._fmt(last["cop"], 1), k=self._fmt(last.get("kwh") or 0), o=self._fmt(last.get("t") or 0))

    async def _status(self, _slots: dict) -> str:
        ref = self._state("T1Zuluft")
        if ref is None or ref.state == "unavailable":
            return self.say["offline"]
        parts = [self.say["fault"] if (s := self._state("Stoerung")) and s.state == "on" else
                 self.say["filter_soon"] if (f := self._state("FilterRestStunden_warning")) and f.state == "on" else self.say["ok"]]
        op, lvl = self._state("AktuellerBetrieb"), self._num("IstLuefterstufe") or self._num("Luefterstufe")
        if op and op.state not in ("unknown", "unavailable") and lvl is not None:
            parts.append(self.say["op"].format(op=await self._op_name(op), l=round(lvl)))
        return " ".join(parts)

    async def _op_name(self, st) -> str:
        """The operation as Home Assistant shows it (its state translated into the language of the question)."""
        from homeassistant.helpers import translation  # noqa: PLC0415 - only needed here

        key = f"component.proxon_control.entity.sensor.operation.state.{st.state}"
        names = await translation.async_get_translations(self.hass, self.lang, "entity", ["proxon_control"])
        return str(names.get(key, st.state))

    async def _filter(self, _slots: dict) -> str:
        st = self._state("FilterRestStunden")
        v = self._num("FilterRestStunden")
        if v is None or st is None:
            return self.say["none"]
        hours = v * UNITS_TO_HOURS.get(st.attributes.get("unit_of_measurement"), 1)
        return self.say["filter_due"] if hours <= 0 else self.say["filter"].format(d=self._fmt(hours / 24))

    async def _level(self, slots: dict) -> str:
        level = parse_level(slots.get("level", ""))
        if level is None or not 1 <= level <= 4:
            return self.say["level_bad"]
        mode, boost = self._state("Betriebsart"), self._state("Intensivlueftung")
        if (mode and mode.state == "eco_comfort") or (boost and boost.state == "on"):
            return self.say["level_locked"]
        eid = entity_ids(self.hass, self.entry).get("Luefterstufe")
        if not eid:
            return self.say["none"]
        try:
            await self.hass.services.async_call("number", "set_value", {"entity_id": eid, "value": level}, blocking=True)
        except Exception as err:  # noqa: BLE001 - say what went wrong instead of failing silently
            return str(err)
        return self.say["level"].format(l=level)

    async def _party(self, on: bool) -> str:
        coordinator = getattr(self.entry, "runtime_data", None)
        if coordinator is None:
            return self.say["none"]
        party = coordinator.party
        if not on and not party.active:
            return self.say["party_none"]
        try:
            await (party.async_turn_on() if on else party.async_turn_off())
        except Exception as err:  # noqa: BLE001 - say why (read only, holiday mode, a write refused)
            return str(err) or self.say["none"]
        if not on:
            return self.say["party_off"]
        from homeassistant.util import dt as dt_util  # noqa: PLC0415

        until = party.until
        return self.say["party_on"].format(t=dt_util.as_local(until).strftime("%H:%M") if until else "–")

    async def _party_on(self, _slots: dict) -> str:
        return await self._party(True)

    async def _party_off(self, _slots: dict) -> str:
        return await self._party(False)

    async def _power(self, _slots: dict) -> str:
        k = self._num("EnergieGesamtHeute")
        return self.say["none"] if k is None else self.say["power"].format(k=self._fmt(k, 1))

    async def _week(self, _slots: dict) -> str:
        st = self._state("AusblickStrom")
        days = (st.attributes.get("days") if st else None) or []
        if not days:
            return self.say["week_none"]
        from datetime import date  # noqa: PLC0415

        top = max(days, key=lambda d: d.get("power") or 0)
        name = self.say["days"].split(",")[date.fromisoformat(top["d"]).weekday()]
        return self.say["week"].format(k=self._fmt(sum(d.get("power") or 0 for d in days)), d=name, m=self._fmt(top.get("power") or 0, 1))


@callback
def async_setup_assist(hass: HomeAssistant, entry: ConfigEntry) -> CALLBACK_TYPE:
    """The sentences for Assist, once Home Assistant's conversation agent is there (now or when it has been set up)."""
    removers: list[CALLBACK_TYPE] = []
    done: list[bool] = []

    @callback
    def register() -> None:
        if done:
            return
        done.append(True)
        try:
            from homeassistant.components.conversation.agent_manager import get_agent_manager  # noqa: PLC0415
        except ImportError:  # pragma: no cover - a Home Assistant without it
            return
        manager = get_agent_manager(hass)

        def make(kind: str, lang: str) -> Callable[[Any, Any], Awaitable[str | None]]:
            async def respond(_user_input: Any, result: Any) -> str | None:
                ents = getattr(result, "entities", None) or {}
                slots = {name: str(getattr(ent, "value", "") or getattr(ent, "text", "")) for name, ent in ents.items()}
                return await Assist(hass, entry, lang).answer(kind, slots)
            return respond

        try:  # both languages: the answer in the language of the question
            for lang, kinds in SENTENCES.items():
                for kind, sentences in kinds.items():
                    removers.append(manager.register_trigger(sentences, make(kind, lang)))
        except Exception as err:  # noqa: BLE001 - the conversation interface changed: Assist just doesn't know the sentences
            _LOGGER.warning("Assist sentences not registered: %s", err)

    if "conversation" in hass.config.components:
        register()
    else:
        @callback
        def loaded(event: Event) -> None:
            if event.data.get(ATTR_COMPONENT) == "conversation":
                register()
        removers.append(hass.bus.async_listen(EVENT_COMPONENT_LOADED, loaded))

    @callback
    def remove() -> None:
        for r in removers:
            r()
    return remove
