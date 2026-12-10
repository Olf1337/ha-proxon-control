"""1.2.6: defrosting - compressor status 4 (hot gas through the solenoid valve), as seen on a real FWT on a cold night."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.runtime import RuntimeTracker, defrosting

from .test_comfort import set_raw
from .test_integration import eid, setup

T0 = datetime(2026, 12, 9, 0, 0)


def test_defrosting_from_the_compressor_status() -> None:
    assert defrosting({"StatusKompressor": 4.0}) is True
    assert defrosting({"StatusKompressor": 3.0}) is False
    assert defrosting({}) is None


def test_defrosts_counted_today() -> None:
    tr = RuntimeTracker()
    heat = {"StatusKompressor": 3.0, "DrehzahlKompressor": 5800.0, "LeistungKompressor": 700.0}
    thaw = {"StatusKompressor": 4.0, "DrehzahlKompressor": 5400.0, "LeistungKompressor": 600.0}
    tr.update(heat, T0 + timedelta(hours=1))
    tr.update(thaw, T0 + timedelta(hours=1, minutes=1))
    out = tr.update(heat, T0 + timedelta(hours=1, minutes=8))
    assert out["AbtauenStartsHeute"] == 1 and out["AbtauenLaufzeitHeute"] == round(7 / 60, 2)
    assert out["KompressorStartsHeute"] == 0  # the compressor keeps running while it defrosts
    assert out["AbtauenEnergieHeute"] == round(0.7 * 7 / 60, 3)  # its power while defrosting
    assert "KompressorEnergieHeute" not in out
    # across midnight: the defrost before midnight belongs to yesterday
    tr.update(thaw, T0 + timedelta(hours=23, minutes=58))
    out = tr.update(thaw, T0 + timedelta(days=1, minutes=2))
    assert out["AbtauenEnergieHeute"] == round(0.6 * 2 / 60, 3)
    assert out["AbtauenEnergieGestern"] == round(0.7 * 7 / 60 + 0.6 * 2 / 60, 3)


async def test_defrost_sensor(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    thaw = eid(hass, "binary_sensor", "Abtauen")
    assert hass.states.get(thaw).state == "off"
    set_raw(device, StatusKompressor=4)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(thaw).state == "on"
    assert hass.states.get(eid(hass, "sensor", "AbtauenStartsHeute")) is not None
    minutes = hass.states.get(eid(hass, "sensor", "AbtauenLaufzeitHeute"))
    assert minutes.attributes["unit_of_measurement"] == "min"
    coordinator = entry.runtime_data
    coordinator.async_set_updated_data({**coordinator.data, "AbtauenStartsHeute": 5.0, "AbtauenLaufzeitHeute": 0.71,
                                        "AbtauenStartsGestern": 0.0, "AbtauenLaufzeitGestern": 0.0})
    await hass.async_block_till_done()
    attrs = hass.states.get(minutes.entity_id).attributes
    assert attrs["average_minutes"] == 8.5 and attrs["average_minutes_yesterday"] is None
