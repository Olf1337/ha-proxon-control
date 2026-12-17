"""House check, weekly report and the energy dashboard with one click."""
from __future__ import annotations

from datetime import date, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
import pytest

from custom_components.proxon_control import house as HOUSE
from custom_components.proxon_control import report as REP

from .test_integration import call, eid, setup

DOMAIN = "proxon_control"
TODAY = date(2026, 12, 17)


def days(n: int = 40, hp: bool = True) -> list[dict]:
    """Heat falling 2.4 kWh a day per degree, 0 at 16 °C; the heat pump's part 1.2 kWh per degree."""
    out = []
    for i in range(n):
        t = -4 + (i % 15)
        p = {"d": (TODAY - timedelta(days=n - i)).isoformat(), "t": float(t), "kwh": round(2.4 * (16 - t), 1)}
        if hp:
            p["kwh_hp"] = round(1.2 * (16 - t), 1)
        out.append(p)
    return out


def test_house_check() -> None:
    c = HOUSE.check(days(hp=False), None, TODAY)  # only the heat into the supply air so far: no heating limit, no class
    assert c["heat_loss"] == 100 and c["basis"] == "supply_air" and c["limit"] is None and c["class"] is None  # 2.4 kWh/K/d
    assert HOUSE.check(days(hp=False), 160.0, TODAY)["class"] is None
    c = HOUSE.check(days(), None, TODAY)  # the heat pump's heat: 1.2 kWh/K/d = 50 W/K, 0 at 16 °C
    assert c["heat_loss"] == 50 and c["basis"] == "heat_pump" and c["limit"] == 16.0 and c["year_estimated"] and c["class"] is None
    assert c["year_kwh"] == round(sum(n * max(0.0, 1.2 * (16 - t)) for t, n in zip(HOUSE.REF_MONTHS, HOUSE.REF_DAYS, strict=True)))
    c = HOUSE.check(days(), 160.0, TODAY)
    assert c["load"] == 1600 and c["load_m2"] == 10.0 and c["class"] == "passive"  # 50 W/K x 32 K
    assert HOUSE.check(days(), 60.0, TODAY)["class"] == "kfw55"  # 27 W/m²
    assert HOUSE.check(days(10), None, TODAY) is None  # too few days
    assert HOUSE.check([{k: v for k, v in p.items() if k != "kwh_hp"} | {"kwh": 30.0} for p in days()], None, TODAY) is None  # flat


async def test_house_sensor_and_area(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    entry.runtime_data.heat.d.days = days()
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "Wohnflaeche"), value=160)
    assert entry.options["living_area"] == 160.0
    entry.runtime_data.async_update_listeners()
    await hass.async_block_till_done()
    state = hass.states.get(eid(hass, "sensor", "HausHeizverlust"))
    assert state.state == "50" and state.attributes["class"] == "passive" and state.attributes["area"] == 160.0
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "Wohnflaeche"), value=0)
    assert "living_area" not in entry.options


def week(start: date, cop: float = 4.0, rod_h: float = 0.0) -> list[dict]:
    return [{"d": (start + timedelta(days=i)).isoformat(), "t": 2.0, "kwh": 40.0, "cop": cop, "thaw": 3, "rod": 1 if rod_h else 0,
             "rod_h": rod_h, "rod_kwh": rod_h * 1.5, "rod_boost_h": rod_h / 2} for i in range(7)]


def test_weekly_report() -> None:
    monday = date(2026, 12, 7)
    title, text = REP.render_week([*week(monday - timedelta(days=7), cop=5.0), *week(monday, rod_h=1.0)], monday, "de", 30.0)
    assert title == "Proxon – Woche 07.12. bis 13.12."
    assert "Wärme: **280 kWh**" in text and "Strom: **70 kWh** · COP **4,0** (Vorwoche COP 5,0)" in text and "Kosten: **21,00 €**" in text
    assert "Heizstab: **10,5 kWh** in 7,0 h · davon Boost 3,5 h · Heizstab lief an 7 Tagen" in text and "Abtauen: 21-mal" in text
    assert REP.render_week(week(monday)[:3], monday, "de") is None
    assert REP.last_monday(date(2026, 12, 17)) == date(2026, 12, 7)


async def test_weekly_report_sent_once_on_monday(hass: HomeAssistant, device) -> None:
    from datetime import datetime

    entry = await setup(hass)
    rep = entry.runtime_data.report
    rep._week_sent = None  # the start may have looked already (a Monday to Wednesday in the test's time zone)
    entry.runtime_data.heat.d.days = week(date(2026, 12, 7))
    sent = []
    rep._notify = lambda title, message, kind: sent.append((kind, title)) or _done()  # type: ignore[method-assign]
    await rep._async_week_due(datetime(2026, 12, 14, 7, 0))  # before 8 am
    await rep._async_week_due(datetime(2026, 12, 14, 9, 0))
    await rep._async_week_due(datetime(2026, 12, 14, 10, 0))  # once only
    assert sent == [("week", "Proxon – week Dec 07 to Dec 13")] or sent == [("week", "Proxon – Woche 07.12. bis 13.12.")]
    await rep._async_week_due(datetime(2026, 12, 17, 9, 0))  # Thursday: too late for a new one
    assert len(sent) == 1
    with pytest.raises(HomeAssistantError):  # the button with too few days
        entry.runtime_data.heat.d.days = []
        await call(hass, "button", "press", entity_id=eid(hass, "button", "WochenberichtSenden"))


async def _done() -> None:
    return None


async def test_energy_dashboard(hass: HomeAssistant, device) -> None:
    from homeassistant.components.energy.data import async_get_manager

    await setup(hass)
    manager = await async_get_manager(hass)
    await manager.async_update({"device_consumption": [{"stat_consumption": "sensor.fridge"}]})
    res = await hass.services.async_call(DOMAIN, "add_to_energy_dashboard", {}, blocking=True, return_response=True)
    total = eid(hass, "sensor", "EnergieGesamt")
    items = manager.data["device_consumption"]
    assert res["added"] >= 3 and items[0] == {"stat_consumption": "sensor.fridge"}
    by = {d["stat_consumption"]: d for d in items}
    assert total in by and by[eid(hass, "sensor", "EnergieKompressor")]["included_in_stat"] == total
    assert "included_in_stat" not in by[total]
    again = await hass.services.async_call(DOMAIN, "add_to_energy_dashboard", {}, blocking=True, return_response=True)
    assert again["added"] == 0 and len(manager.data["device_consumption"]) == len(items)
