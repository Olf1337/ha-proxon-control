"""The immersion heater's balance: day fields, month sums, the boost's part, "often", the sensor and the monthly report."""
from __future__ import annotations

from datetime import datetime

from homeassistant.core import HomeAssistant

from custom_components.proxon_control import report as REP
from custom_components.proxon_control import rod as ROD
from custom_components.proxon_control.heat import HeatTracker
from custom_components.proxon_control.runtime import RuntimeTracker

from .test_integration import eid, setup


def test_day_fields_from_relay_power_and_the_boost() -> None:
    rt, heat = RuntimeTracker(), HeatTracker()
    base = {"T3Frischluft": 2.0, "T300RelaisHeizstab": 0.0, "HeizstabBoostAktiv": 0.0, "LeistungHeizstab": 0.0}
    t0 = datetime(2026, 12, 17, 8, 0)
    for minute, (relay, boost) in enumerate([(0, 0), (1, 1), (1, 1), (1, 1), (1, 0), (0, 0)]):
        now = t0.replace(minute=minute * 10)
        v = {**base, "T300RelaisHeizstab": float(relay), "HeizstabBoostAktiv": float(boost), "LeistungHeizstab": 1500.0 if relay else 0.0}
        v.update(rt.update(v, now))
        heat.update({"WaermeleistungWaermepumpe": 0.0}, v, now, price_ct=30.0)
    p = heat.day_point()
    assert p["rod"] == 1 and p["rod_h"] == 0.67 and p["rod_boost_h"] == 0.5  # 40 min on, 30 of them with the boost
    assert p["rod_kwh"] == 1.0 and p["rod_ct"] == 30.0


def test_no_heater_no_fields() -> None:
    heat = HeatTracker()
    heat.update({"WaermeleistungWaermepumpe": 0.0}, {"T3Frischluft": 2.0}, datetime(2026, 12, 17, 8, 0))
    assert "rod_h" not in heat.day_point()


def test_month_balance_and_often() -> None:
    days = [{"d": f"2026-12-{i:02d}", "rod": 1, "rod_h": 1.0 if i % 2 else 0.0, "rod_kwh": 1.5 if i % 2 else 0.0,
             "rod_ct": 45.0 if i % 2 else None, "rod_boost_h": 0.5 if i % 2 else 0.0} for i in range(1, 11)]
    days.append({"d": "2026-11-30", "rod_h": 9.0, "rod_kwh": 13.5})
    b = ROD.month_balance(days, "2026-12-")
    assert b == {"kwh": 7.5, "hours": 5.0, "starts": 10, "cost": 2.25, "boost_hours": 2.5, "boost_share": 50, "days_on": 5, "days": 10}
    assert ROD.month_balance([{"d": "2026-12-01", "t": 1.0}], "2026-12-") is None  # no heater fields
    assert ROD.often(days[:10]) is None  # every other day: 3-4 of the last 7
    assert ROD.often([{**d, "rod_h": 1.0} for d in days[:10]]) == 7


def test_report_line() -> None:
    days = [{"d": f"2026-11-{i:02d}", "t": 3.0, "kwh": 40.0, "cop": 4.0, "rod": 1, "rod_h": 0.5, "rod_kwh": 0.75, "rod_ct": 22.5,
             "rod_boost_h": 0.25} for i in range(1, 31)]
    title, text = REP.render(days, 2026, 11, "de")
    assert "Heizstab: **22,5 kWh** in 15,0 h · 6,75 € · davon Boost 7,5 h" in text
    _, text_en = REP.render([{k: v for k, v in d.items() if not k.startswith("rod")} for d in days], 2026, 11, "en")
    assert "heater" not in text_en


async def test_sensor(hass: HomeAssistant, device) -> None:
    await setup(hass)
    state = hass.states.get(eid(hass, "sensor", "HeizstabMonat"))
    assert state is not None and "boost_share" in state.attributes and "often_days" in state.attributes
