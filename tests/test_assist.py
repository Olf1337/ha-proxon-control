"""Assist: the sentences are registered in both languages once the conversation agent is there, and each answers from the
unit's entities (the fan level through its number entity)."""
from __future__ import annotations

import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from homeassistant.const import EVENT_COMPONENT_LOADED
from homeassistant.core import HomeAssistant

from custom_components.proxon_control import assist as A

from .test_integration import eid, setup


class FakeManager:
    def __init__(self) -> None:
        self.triggers: list[tuple[list[str], object]] = []

    def register_trigger(self, sentences, callback):
        self.triggers.append((sentences, callback))
        return lambda: self.triggers.remove((sentences, callback))


def agent(manager: FakeManager):
    """Home Assistant's conversation agent stood in for (its library isn't installed for the tests)."""
    mod = ModuleType("homeassistant.components.conversation.agent_manager")
    mod.get_agent_manager = lambda hass: manager  # type: ignore[attr-defined]
    return patch.dict(sys.modules, {"homeassistant.components.conversation": ModuleType("homeassistant.components.conversation"),
                                    "homeassistant.components.conversation.agent_manager": mod})


def test_level_words() -> None:
    assert [A.parse_level(x) for x in ("3", "Stufe 2", "drei", "four", "fünf", "")] == [3, 2, 3, 4, None, None]


async def ask(manager: FakeManager, sentence: str, level: str | None = None) -> str | None:
    for sentences, respond in manager.triggers:
        if sentence in sentences:
            result = SimpleNamespace(entities={"level": SimpleNamespace(value=level, text=level)} if level else {})
            return await respond(None, result)
    raise AssertionError(f"no trigger for {sentence}")


async def test_registered_when_the_agent_comes_and_answers(hass: HomeAssistant, device) -> None:
    manager = FakeManager()
    with agent(manager):
        entry = await setup(hass)
        assert manager.triggers == []  # no conversation agent yet
        hass.bus.async_fire(EVENT_COMPONENT_LOADED, {"component": "conversation"})
        await hass.async_block_till_done()
        assert len(manager.triggers) == len(A.SENTENCES["de"]) + len(A.SENTENCES["en"])
        de, en = A.SENTENCES["de"], A.SENTENCES["en"]
        hass.states.async_set(eid(hass, "sensor", "WarmwasserIstTemperatur"), "48.2")
        hass.states.async_set(eid(hass, "sensor", "WarmwasserDuschminuten"), "35")
        assert await ask(manager, de["shower"][0]) == "Das Warmwasser hat 48 Grad und reicht für etwa 35 Minuten Duschen."
        assert await ask(manager, en["shower"][0]) == "The hot water is at 48 degrees, enough for about 35 minutes of showering."
        assert await ask(manager, de["cop"][0]) == "Für gestern habe ich noch keinen COP."
        cop = eid(hass, "sensor", "COPWaermepumpeHeute")
        hass.states.async_set(cop, "3.9", {"days": [{"d": "2026-12-15", "t": 2.4, "cop": 3.84, "kwh": 41.6}]})
        assert await ask(manager, de["cop"][0]) == "Gestern lag der COP bei 3,8, mit 42 Kilowattstunden Wärme bei 2 Grad draußen."
        assert (await ask(manager, de["status"][0])).startswith(("Alles in Ordnung.", "Der Filter", "Die Anlage meldet"))
        assert "Tagen" in await ask(manager, de["filter"][0]) or "jetzt" in await ask(manager, de["filter"][0])
        assert await ask(manager, de["level"][0], "9") == "Die Stufe geht von 1 bis 4."
        assert await ask(manager, de["week"][0]) == "Für einen Ausblick fehlen mir noch Tage oder eine Wettervorhersage."
        hass.states.async_set(eid(hass, "sensor", "AusblickStrom"), "30", {"days": [
            {"d": "2026-12-20", "power": 10.0}, {"d": "2026-12-21", "power": 20.0}]})
        assert await ask(manager, de["week"][0]) == "In den nächsten 7 Tagen etwa 30 Kilowattstunden Strom, am meisten am Montag mit 20,0 Kilowattstunden."
        await hass.config_entries.async_unload(entry.entry_id)
        assert manager.triggers == []


async def test_fan_level_by_voice(hass: HomeAssistant, device) -> None:
    manager = FakeManager()
    hass.config.components.add("conversation")
    with agent(manager):
        await setup(hass)
    de = A.SENTENCES["de"]
    level = eid(hass, "number", "Luefterstufe")
    hass.states.async_set(eid(hass, "select", "Betriebsart"), "eco_manual")
    hass.states.async_set(eid(hass, "switch", "Intensivlueftung"), "off")
    with patch("homeassistant.core.ServiceRegistry.async_call") as call:
        assert await ask(manager, de["level"][0], "drei") == "Die Lüftung läuft jetzt auf Stufe 3."
        assert call.call_args.args[:3] == ("number", "set_value", {"entity_id": level, "value": 3})
    hass.states.async_set(eid(hass, "select", "Betriebsart"), "eco_comfort")
    assert (await ask(manager, de["level"][0], "2")).startswith("Im Betrieb ECO Komfort")


async def test_party_by_voice(hass: HomeAssistant, device) -> None:
    manager = FakeManager()
    hass.config.components.add("conversation")
    with agent(manager):
        await setup(hass)
    de = A.SENTENCES["de"]
    assert await ask(manager, de["party_off"][0]) == "Der Partymodus ist gerade nicht an."
    assert (await ask(manager, de["party_on"][0])).startswith("Partymodus an: Intensivlüftung und alle Räume 1 Grad wärmer bis ")
    assert hass.states.get(eid(hass, "switch", "Partymodus")).state == "on"
    assert await ask(manager, de["party_off"][0]) == "Partymodus beendet, alles wieder wie vorher."
