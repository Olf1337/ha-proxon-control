"""1.2.9: an open window seen from a room's falling temperature (optionally its heating panel locked meanwhile), the fans'
setting per level, and the fans speeding up as the filters fill."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control import registers as R
from custom_components.proxon_control.heat import fan_trend
from custom_components.proxon_control.windows import WindowWatch

from .test_comfort import set_raw
from .test_integration import eid, setup


def test_window_opens_on_a_fast_drop_and_closes_when_it_warms_again() -> None:
    w, t0 = WindowWatch(), datetime(2026, 12, 13, 8, 0)
    temps = [21.0, 21.0, 20.6, 20.2, 19.8, 19.6, 19.6, 19.7, 19.95]  # one reading a minute: window open after 4 minutes
    states = [w.update({"NBE2Temperatur": v, "NBE1Temperatur": 20.0}, t0 + timedelta(minutes=i))["NBE2FensterOffen"] for i, v in enumerate(temps)]
    assert states == [0, 0, 0, 0, 1, 1, 1, 1, 0]
    assert w.update({"NBE1Temperatur": 20.0}, t0)["NBE1FensterOffen"] == 0
    # slow cooling (night setback) is no window
    w2 = WindowWatch()
    assert not any(w2.update({"NBE0Temperatur": 21 - i * 0.05}, t0 + timedelta(minutes=i))["NBE0FensterOffen"] for i in range(40))
    # a window left open for long: after 45 minutes no longer news
    w3 = WindowWatch()
    for i in range(60):
        out = w3.update({"NBE3Temperatur": max(17.0, 21 - i * 0.5)}, t0 + timedelta(minutes=i))
    assert out["NBE3FensterOffen"] == 0


def test_fan_trend_against_the_best_week() -> None:
    days = [{"d": f"d{i}", "rpm": {"2": [1500 + i * 2, 1500 + i * 2]}} for i in range(40)]
    out = fan_trend(days)
    assert out["LuefterAnstiegStufe"] == 2.0 and 4 < out["LuefterAnstieg"] < 6
    assert fan_trend(days[:5])["LuefterAnstieg"] is None


def test_fan_settings_per_level_read() -> None:
    for i, holding in ((1, 2), (4, 5)):
        assert R.BY_KEY[f"ZuluftStufe{i}"].read == (0, holding) and R.BY_KEY[f"AbluftStufe{i}"].read == (0, holding + 4)
        assert R.BY_KEY[f"ZuluftStufe{i}"].write is None


async def test_window_locks_and_releases_the_heating_panel(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    set_raw(device, NBE0PTC=1)
    await coord.async_refresh()
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid(hass, "switch", "FensterHeizsperre")}, blocking=True)
    device.writes.clear()
    from homeassistant.util import dt as dt_util

    t = dt_util.now() + timedelta(hours=1)
    coord.windows.update({"NBE0Temperatur": 21.0}, t)
    coord.windows.update({"NBE0Temperatur": 19.5}, t + timedelta(minutes=3))  # open
    assert coord.windows.is_open(0)
    await coord._window_heaters({"NBE0PTC": 1.0})
    assert device.writes[-1]["value"] == 0 and 0 in coord._window_locked
    coord.windows.update({"NBE0Temperatur": 20.0}, t + timedelta(minutes=8))  # warmer again: closed
    await coord._window_heaters({"NBE0PTC": 0.0})
    assert device.writes[-1]["value"] == 1 and not coord._window_locked
    assert hass.states.get(eid(hass, "binary_sensor", "NBE0FensterOffen")) is not None
