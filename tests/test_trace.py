"""The recording of state changes for the diagnostics download (to find out how a unit defrosts)."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.proxon_control.diagnostics import async_get_config_entry_diagnostics
from custom_components.proxon_control.trace import ChangeTrace

from .test_integration import setup


def test_a_row_only_when_something_switches() -> None:
    trace, t = ChangeTrace(max_rows=3), datetime(2026, 12, 8, 3, 0)
    base = {"DrehzahlKompressor": 4200.0, "Kuehlbetrieb4Wegeventil": 0.0, "StundenAbtauen": 370, "T3Frischluft": -1.0}
    assert trace.update(base, t)
    assert not trace.update({**base, "DrehzahlKompressor": 4500.0, "T3Frischluft": -1.5}, t + timedelta(seconds=10))  # still on
    assert trace.update({**base, "DrehzahlKompressor": 0.0}, t + timedelta(minutes=1))  # off
    assert trace.update({**base, "DrehzahlKompressor": 0.0, "StundenAbtauen": 372}, t + timedelta(minutes=2))  # counter step
    assert trace.update(base, t + timedelta(minutes=3))
    rows = trace.dump()
    assert len(rows) == 3  # the oldest is gone (3 kept)
    assert [r["t"][11:16] for r in rows] == ["03:01", "03:02", "03:03"] and rows[1]["StundenAbtauen"] == 372
    other = ChangeTrace()
    other.load(rows + ["junk", {"no": "time"}])
    assert other.dump() == rows


async def test_the_recording_is_in_the_diagnostics_and_kept(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    device.raw[(False, 1, 40)] = 0  # the compressor stops
    await coord.async_refresh()
    await hass.async_block_till_done()
    diag = await async_get_config_entry_diagnostics(hass, entry)
    rows = diag["recording"]
    assert len(rows) >= 2 and rows[-1]["DrehzahlKompressor"] == 0 and "T3Frischluft" in rows[-1]
    await coord._trace_store.async_save(coord.trace.dump())
    coord.trace = ChangeTrace()
    await coord.async_load_runtime()
    assert coord.trace.dump() == rows
