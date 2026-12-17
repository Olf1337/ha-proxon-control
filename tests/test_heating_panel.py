"""1.2.7: each room's heating panel - running time today, and its energy with an entered power."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control import runtime

from .test_integration import call, eid, setup

T0 = datetime(2026, 12, 10, 0, 0)


def test_panel_running_time(monkeypatch) -> None:
    # room 1's panel heats while "heats" is set (as the heating panel sensor tells it); there is no room 0
    monkeypatch.setattr(runtime, "element_state", lambda values, i: ("heating" if values.get("heats") else "ready") if i == 1 else None)
    tr = runtime.RuntimeTracker()
    tr.update({"heats": 0}, T0 + timedelta(hours=6))
    for minutes in (5, 15, 25):  # heating for 30 minutes, read every 10
        tr.update({"heats": 1}, T0 + timedelta(hours=6, minutes=minutes))
    out = tr.update({"heats": 0}, T0 + timedelta(hours=6, minutes=35))
    assert out["NBE1HeizpanelStartsHeute"] == 1 and out["NBE1HeizpanelLaufzeitHeute"] == 0.5
    assert "NBE0HeizpanelLaufzeitHeute" not in out
    assert "NBE0Heizpanel" not in tr.dump()  # no room, nothing kept


async def test_panel_power_and_energy(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coordinator = entry.runtime_data
    runtime = eid(hass, "sensor", "NBE1HeizpanelLaufzeitHeute")
    assert hass.states.get(runtime).attributes["unit_of_measurement"] == "min"
    power = eid(hass, "number", "NBE1HeizpanelLeistung")
    assert hass.states.get(power).state == "0.0"
    assert coordinator.panel_energy({"NBE1HeizpanelLaufzeitHeute": 0.5}) == {}
    await call(hass, "number", "set_value", entity_id=power, value=800)
    await hass.async_block_till_done()
    assert entry.options["panel_power_1"] == 800.0
    assert entry.runtime_data is coordinator  # no reload (it would rebuild the open page): the energy sensor came by itself
    assert coordinator.panel_energy({"NBE1HeizpanelLaufzeitHeute": 0.5, "NBE1HeizpanelLaufzeitGestern": 1.0}) == {
        "NBE1HeizpanelEnergieHeute": 0.4, "NBE1HeizpanelEnergieGestern": 0.8}
    assert hass.states.get(eid(hass, "sensor", "NBE1HeizpanelEnergieHeute")) is not None
    await call(hass, "number", "set_value", entity_id=power, value=0)
    await hass.async_block_till_done()
    assert "panel_power_1" not in entry.options and entry.runtime_data.panel_power == {}
