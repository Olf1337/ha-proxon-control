"""The week ahead: lines through the unit's own days, applied to the weather forecast; a sensor with the days."""
from __future__ import annotations

from datetime import date, timedelta

from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.util import dt as dt_util

from custom_components.proxon_control import outlook as O

from .test_integration import eid, setup


def days(n: int = 40) -> list[dict]:
    """Colder days need more heat at a lower COP and defrost more: heat 60 - 3 t, COP 3 + 0.1 t, defrosts 6 - t."""
    out = []
    for i in range(n):
        t = -6 + i % 20  # -6 .. 13 °C
        out.append({"d": (date(2026, 10, 1) + timedelta(days=i)).isoformat(), "t": float(t), "kwh": 60 - 3 * t, "cop": round(3 + 0.1 * t, 2), "thaw": max(0, 6 - t)})
    return out


def test_fit_and_predict() -> None:
    model = O.fit(days())
    assert model is not None and model["n"] == 40
    a, b = model["heat"]
    assert round(a, 6) == 60 and round(b, 6) == -3
    week = O.predict(model, [{"datetime": "2026-12-17T00:00:00+01:00", "temperature": 2.0, "templow": -2.0},
                             {"datetime": "2026-12-18", "temperature": 24.0, "templow": 16.0},
                             {"datetime": "2026-12-19", "temperature": None}], price_ct=30.0)
    assert week[0] == {"d": "2026-12-17", "t": 0.0, "heat": 60.0, "cop": 3.0, "power": 20.0, "cost": 6.0, "thaw": 6}
    assert week[1]["heat"] == 0.0 and week[1]["power"] == 0.0 and week[1]["thaw"] == 0  # 20 °C: no heat, no defrosts
    assert len(week) == 2  # a day without a temperature is left out
    assert O.fit(days(10)) is None  # too few days
    assert O.fit([{**p, "t": 5.0} for p in days()]) is None  # all at one temperature: no line
    assert len(O.demo_forecast(date(2026, 12, 16))) == 7


async def test_sensor_from_the_weather_forecast(hass: HomeAssistant, device) -> None:
    calls: list[ServiceCall] = []

    async def forecasts(call: ServiceCall) -> ServiceResponse:
        calls.append(call)
        start = dt_util.now().date()
        return {"weather.home": {"forecast": [{"datetime": (start + timedelta(days=i)).isoformat(), "temperature": 4.0 - i, "templow": -i}
                                              for i in range(9)]}}

    hass.states.async_set("weather.home", "cloudy", {"friendly_name": "Zuhause"})
    hass.services.async_register("weather", "get_forecasts", forecasts, supports_response=SupportsResponse.ONLY)
    entry = await setup(hass)
    sensor = eid(hass, "sensor", "AusblickStrom")
    assert hass.states.get(sensor).state == "unknown"  # no days learned yet
    entry.runtime_data.heat.d.days = days()
    await entry.runtime_data.outlook.async_refresh()
    await hass.async_block_till_done()
    state = hass.states.get(sensor)
    week = state.attributes["days"]
    assert len(week) == 7 and week[0]["d"] == (dt_util.now().date() + timedelta(days=1)).isoformat()  # today itself is not ahead
    assert float(state.state) == round(sum(d["power"] for d in week), 1) and state.attributes["weather_entity"] == "weather.home"
    assert state.attributes["learned_days"] == 40 and state.attributes["heat"] > 0
    assert calls[-1].data == {"entity_id": "weather.home", "type": "daily"}


async def test_chosen_weather_entity_and_a_broken_one(hass: HomeAssistant, device) -> None:
    async def broken(call: ServiceCall) -> ServiceResponse:
        raise ValueError("no daily forecast")

    hass.states.async_set("weather.a", "sunny")
    hass.states.async_set("weather.b", "sunny")
    hass.services.async_register("weather", "get_forecasts", broken, supports_response=SupportsResponse.ONLY)
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "weather_entity": "weather.b"})
    entry.runtime_data.heat.d.days = days()
    await entry.runtime_data.outlook.async_refresh()
    assert entry.runtime_data.outlook.weather == "weather.b" and entry.runtime_data.outlook.days == []
