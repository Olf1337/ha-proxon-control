"""Days, counters and curves are written while Home Assistant runs (every two minutes) and when the integration is reloaded."""
from __future__ import annotations

from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.proxon_control import coordinator as coord_mod
from custom_components.proxon_control.demo import demo_days, fill_days

from .test_integration import setup


async def test_reload_keeps_the_days(hass: HomeAssistant, device) -> None:
    # issue 12: after "Reload" the days and "heat today" were gone - only written when Home Assistant stopped
    entry = await setup(hass)
    day = demo_days(dt_util.now().date())[0]
    entry.runtime_data.heat.d.days = [day]
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert day["d"] in [p.get("d") for p in entry.runtime_data.heat.d.days]


def test_demo_days_cost_only_their_own_energy() -> None:
    # a day counted without the heater kept the sample day's cost: 4.17 for 2.53 kWh in the month
    today = dt_util.now().date()
    sample = next(p for p in reversed(demo_days(today)) if p.get("rod_ct"))
    idle = {**sample, "rod": 0, "rod_h": 0.0, "rod_kwh": 0.0, "rod_ct": None}
    day = next(p for p in fill_days([idle], today) if p["d"] == sample["d"])
    assert day["rod_kwh"] == 0.0 and day["rod_ct"] is None
    for p in fill_days([], today):
        assert p.get("rod_ct") is None or abs(p["rod_ct"] - p["rod_kwh"] * 31) < 0.2


async def test_stores_written_at_most_every_two_and_five_minutes(hass: HomeAssistant, device, monkeypatch) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    runtime, trace = MagicMock(), MagicMock()
    monkeypatch.setattr(coord._runtime_store, "async_delay_save", runtime)
    monkeypatch.setattr(coord._trace_store, "async_delay_save", trace)
    now = [1000.0]
    monkeypatch.setattr(coord_mod.time, "monotonic", lambda: now[0])
    coord._runtime_saved = coord._trace_saved = float("-inf")
    coord._trace_dirty = True
    coord._save_soon()
    assert runtime.call_count == 1 and trace.call_count == 1
    for step in (10, 50, 100):  # queries every few seconds: no new hand-over, so the pending write is not pushed back
        now[0] = 1000.0 + step
        coord._trace_dirty = True
        coord._save_soon()
    assert runtime.call_count == 1 and trace.call_count == 1
    now[0] = 1121.0
    coord._save_soon()
    assert runtime.call_count == 2 and trace.call_count == 1  # the trace only after five minutes
    now[0] = 1301.0
    coord._save_soon()
    assert trace.call_count == 2
    now[0] = 1700.0
    coord._save_soon()
    assert trace.call_count == 2  # nothing new in the trace: not written again
