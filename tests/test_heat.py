"""1.2.6: where the supply air's heat comes from - heat exchanger and heat pump, COP, today's heat, air volume per level."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.heat import DEFAULT_AIRFLOW, HeatTracker, heat_now

from .test_integration import call, eid, setup

# the user's unit on 10.12.2026 07:54 (level 3)
NIGHT = {"T3Frischluft": 6.9, "T12VorKondensator": 26.8, "T1Zuluft": 49.9, "IstLuefterstufe": 3.0,
         "LeistungKompressor": 510.9, "LeistungLueftung": 58.1}


def test_heat_now_from_the_temperature_steps() -> None:
    out = heat_now(NIGHT, {3: 250.0})
    per_k = 250 * 1.2 * 1005 / 3600
    assert out["LuftmengeAktuell"] == 250.0
    assert out["WaermeleistungWaermetauscher"] == round(per_k * 19.9)
    assert out["WaermeleistungWaermepumpe"] == round(per_k * 23.1)
    assert out["AnteilWaermetauscher"] == round(100 * 19.9 / 43.0, 1)  # needs no air volume
    assert out["COPWaermepumpe"] == round(per_k * 23.1 / 510.9, 2)
    assert out["COPGesamt"] == round(per_k * 43.0 / (510.9 + 58.1), 2)


def test_heat_now_edge_cases() -> None:
    assert heat_now({**NIGHT, "IstLuefterstufe": 0.0}, DEFAULT_AIRFLOW) == {}  # not ventilating
    assert heat_now({"T3Frischluft": 5.0}, DEFAULT_AIRFLOW) == {}
    off = heat_now({**NIGHT, "LeistungKompressor": 0.0, "T1Zuluft": 26.8}, DEFAULT_AIRFLOW)
    assert off["COPWaermepumpe"] is None and off["WaermeleistungWaermepumpe"] == 0.0
    cooling = heat_now({**NIGHT, "T12VorKondensator": 24.0, "T1Zuluft": 16.0, "T3Frischluft": 30.0}, DEFAULT_AIRFLOW)
    assert cooling["WaermeleistungWaermepumpe"] == 0.0 and cooling["AnteilWaermetauscher"] is None


def test_heat_today() -> None:
    tr, t0 = HeatTracker(), datetime(2026, 12, 10, 1, 0)
    now = heat_now(NIGHT, {3: 250.0})
    for minutes in range(0, 61, 10):  # an hour of readings
        out = tr.update(now, NIGHT, t0 + timedelta(minutes=minutes))
    assert out["WaermeWaermepumpeHeute"] == round(now["WaermeleistungWaermepumpe"] / 1000, 2)
    assert out["COPWaermepumpeHeute"] == round(now["WaermeleistungWaermepumpe"] / 510.9, 2)
    out = tr.update(now, NIGHT, t0 + timedelta(hours=1, minutes=30))  # a gap of 30 min: not counted
    assert out["WaermeWaermepumpeHeute"] == round(now["WaermeleistungWaermepumpe"] / 1000, 2)
    out = tr.update(now, NIGHT, t0 + timedelta(days=1))
    assert out["WaermeWaermepumpeHeute"] == 0.0 and out["COPWaermepumpeHeute"] is None
    assert out["WaermeWaermepumpeGestern"] > 0
    restored = HeatTracker()
    restored.load(tr.dump())
    assert restored.dump() == tr.dump()


async def test_airflow_numbers(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    level3 = eid(hass, "number", "LuftmengeStufe3")
    assert hass.states.get(level3).state == str(DEFAULT_AIRFLOW[3])
    assert hass.states.get(level3).attributes["estimated"] is True
    await call(hass, "number", "set_value", entity_id=level3, value=280)
    assert entry.options["airflow_level_3"] == 280.0
    assert hass.states.get(level3).attributes["estimated"] is False
    assert entry.runtime_data.airflow[3] == 280.0


def test_day_point_keeps_the_panels_hours() -> None:
    tr, t0 = HeatTracker(), datetime(2026, 12, 10, 22, 0)
    now = heat_now(NIGHT, {3: 250.0})
    tr.update(now, NIGHT | {"NBE1HeizpanelLaufzeitHeute": 3.254, "NBE2HeizpanelLaufzeitHeute": 0.0}, t0)
    assert tr.day_point()["el_h"] == {"1": 3.25}
    tr.update(now, NIGHT | {"NBE1HeizpanelLaufzeitHeute": 0.0}, t0 + timedelta(hours=3))  # after midnight they start again
    assert tr.days[-1]["el_h"] == {"1": 3.25} and tr.day_point()["el_h"] == {}


def test_heat_price_and_cop_curve() -> None:
    tr, t0 = HeatTracker(), datetime(2026, 12, 10, 1, 0)
    now = heat_now(NIGHT, {3: 250.0})
    for minutes in range(0, 121, 10):  # two hours at 30 ct/kWh
        out = tr.update(now, NIGHT, t0 + timedelta(minutes=minutes), price_ct=30.0)
    cop_hp = now["WaermeleistungWaermepumpe"] / 510.9
    assert abs(out["WaermepreisHeute"] - 30.0 / cop_hp) < 0.2  # the price shared out over the heat
    point = tr.day_point()
    assert point["t"] == 6.9 and point["cop_hp"] == round(cop_hp, 2)
    assert point["cop"] == round((now["WaermeleistungWaermepumpe"] + now["WaermeleistungWaermetauscher"]) / (510.9 + 58.1), 2)
    assert tr.days == []
    tr.update(now, NIGHT, t0 + timedelta(days=1))  # the next day: yesterday becomes a point of the curve
    assert [p["d"] for p in tr.days] == ["2026-12-10"]
    no_price = HeatTracker()
    for minutes in range(0, 61, 10):
        out = no_price.update(now, NIGHT, t0 + timedelta(minutes=minutes))
    assert out["WaermepreisHeute"] is None


async def test_heat_compare_price(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    number = eid(hass, "number", "VergleichspreisWaerme")
    assert hass.states.get(number).state == "0.0"
    await call(hass, "number", "set_value", entity_id=number, value=12)
    assert entry.options["heat_compare_price"] == 12.0 and entry.runtime_data.heat_compare_price == 12.0
    await call(hass, "number", "set_value", entity_id=number, value=0)
    assert "heat_compare_price" not in entry.options


async def test_cop_today_keeps_the_days_while_the_compressor_has_not_run(hass: HomeAssistant, device) -> None:
    """Before the compressor has run 100 Wh today (after midnight, warm days) the COP is unknown - the sensor must stay
    available, or the days it carries (COP curve, months, defrosts, year in review) vanish from the page."""
    entry = await setup(hass)
    coord = entry.runtime_data
    coord.heat.d.days = [{"d": "2026-12-01", "t": 2.0, "cop": 3.5, "kwh": 40.0}]
    coord.heat.d.comp_wh = 0.0
    await coord.async_refresh()
    await hass.async_block_till_done()
    st = hass.states.get(eid(hass, "sensor", "COPWaermepumpeHeute"))
    assert st.state == "unknown" and st.attributes["days"][0]["d"] == "2026-12-01"
