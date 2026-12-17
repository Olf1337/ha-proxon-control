"""Mould watch: the humidity at the coldest spot of each room's walls, and the fans one level up while a room is at risk."""
from __future__ import annotations

from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from homeassistant.core import HomeAssistant
import pytest

from custom_components.proxon_control.mold import MoldWatch, dew_point, spot
from custom_components.proxon_control.registers import MODE_COMFORT, MODE_WINTER

from .test_integration import eid, setup

T0 = datetime(2026, 12, 17, 6, 0)


def air(rh: float, room: float = 17.0, outside: float = -5.0) -> dict:
    return {"LuftfeuchteRel": rh, "T7Abluft": 21.0, "T3Frischluft": outside, "NBE3Temperatur": room, "NBE0Temperatur": 23.0}


def test_physics() -> None:
    assert dew_point(20.0, 50.0) == pytest.approx(9.3, abs=0.1)
    assert spot(20.0, 0.0) == 14.0  # f_Rsi 0.7 (DIN 4108-2)


def test_risk_after_six_hours_and_back() -> None:
    w = MoldWatch()
    out = w.update(air(50), T0)
    assert out["NBE3Schimmelgefahr"] == 0 and out["Taupunkt"] == pytest.approx(10.2, abs=0.2)
    assert w.details(3)["coldest_spot_humidity"] >= 80 and w.details(0)["coldest_spot_humidity"] < w.details(3)["coldest_spot_humidity"]
    assert w.update(air(50), T0 + timedelta(hours=5, minutes=59))["NBE3Schimmelgefahr"] == 0
    assert w.update(air(50), T0 + timedelta(hours=6))["NBE3Schimmelgefahr"] == 1 and w.at_risk() == [3]
    # between 75 and 80 %: stays; below 75 %: gone
    between = next(rh for rh in range(50, 30, -1) if 75 <= _spot(rh) < 80)
    assert w.update(air(between), T0 + timedelta(hours=7))["NBE3Schimmelgefahr"] == 1
    assert w.update(air(35), T0 + timedelta(hours=8))["NBE3Schimmelgefahr"] == 0 and w.at_risk() == []
    # dry winter air: never
    w2 = MoldWatch()
    assert not any(w2.update(air(35), T0 + timedelta(hours=h))["NBE3Schimmelgefahr"] for h in range(12))
    # without humidity, extract or outside air: nothing
    assert MoldWatch().update({"NBE3Temperatur": 17.0}, T0) == {}


def _spot(rh: float) -> float:
    w = MoldWatch()
    w.update(air(rh), T0)
    return w.details(3)["coldest_spot_humidity"]


async def test_fans_up_while_at_risk(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    assert hass.states.get(eid(hass, "switch", "SchimmelLueften")).state == "off"
    assert hass.states.get(eid(hass, "sensor", "Taupunkt")) is not None
    coord.async_write = AsyncMock()
    data = {"Luefterstufe": 2.0, "Betriebsart": float(MODE_WINTER), "Intensivlueftung": 0.0}
    await coord._mold_fans(data, True)
    coord.async_write.assert_awaited_once_with("Luefterstufe", 3.0)
    assert coord._mold_raised == (2, 3)
    await coord._mold_fans({**data, "Luefterstufe": 3.0}, False)
    coord.async_write.assert_awaited_with("Luefterstufe", 2.0)
    assert coord._mold_raised is None
    # changed by hand meanwhile: stays
    coord.async_write.reset_mock()
    await coord._mold_fans(data, True)
    await coord._mold_fans({**data, "Luefterstufe": 1.0}, False)
    assert coord.async_write.await_count == 1
    # ECO comfort, boost ventilation or already level 4: the unit's choice stays
    coord.async_write.reset_mock()
    for other in ({**data, "Betriebsart": float(MODE_COMFORT)}, {**data, "Intensivlueftung": 1.0}, {**data, "Luefterstufe": 4.0}):
        await coord._mold_fans(other, True)
    assert coord.async_write.await_count == 0 and coord._mold_raised is None
