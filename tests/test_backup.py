"""Backing up the days: export, playing back (only missing days), a wrong file, the weekly file with the newest four kept."""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
import pytest

from custom_components.proxon_control import backup as B

from .test_integration import setup

DOMAIN = "proxon_control"


def test_merge_keeps_what_is_there() -> None:
    have = [{"d": "2026-12-01", "kwh": 40.0}]
    days, added = B.merge_days(have, [{"d": "2026-12-01", "kwh": 1.0}, {"d": "2026-11-30", "kwh": 38.0}, {"d": "no date"}, "x"], 400)
    assert added == 1 and days == [{"d": "2026-11-30", "kwh": 38.0}, {"d": "2026-12-01", "kwh": 40.0}]
    assert B.merge_days(have, None, 400) == (have, 0)


async def test_export_and_play_back(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coord = entry.runtime_data
    coord.heat.d.days = [{"d": "2026-12-01", "t": 2.0, "kwh": 40.0}]
    coord.water_learned.clear()
    res = await hass.services.async_call(DOMAIN, "export_data", {}, blocking=True, return_response=True)
    assert res["format"] == "proxon_control_backup" and res["heat_days"] == [{"d": "2026-12-01", "t": 2.0, "kwh": 40.0}]
    assert "password" not in json.dumps(res) and "device_id" not in json.dumps(res)
    backup = {**res, "heat_days": [{"d": "2026-11-30", "t": 1.0, "kwh": 41.0}, {"d": "2026-12-01", "t": 9.0, "kwh": 1.0}],
              "comfort_days": [{"d": "2026-11-30", "r": {"0": [21.0, 0.0, 0.0, 0.0, 24.0]}}], "water_learned": {"lag": 3.0, "rate": 99.0}}
    out = await hass.services.async_call(DOMAIN, "import_data", {"data": backup}, blocking=True, return_response=True)
    assert out == {"heat_days": 1, "comfort_days": 1, "learned": 1}  # the rate is out of its limits
    assert [p["d"] for p in coord.heat.days] == ["2026-11-30", "2026-12-01"] and coord.heat.days[1]["kwh"] == 40.0  # kept
    assert coord.water_learned == {"lag": 3.0}
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "import_data", {"data": {"format": "other"}}, blocking=True, return_response=True)
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "import_data", {"data": {**res, "version": 99}}, blocking=True, return_response=True)


async def test_weekly_file_keeps_the_newest_four(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    auto = entry.runtime_data.backup
    for day in range(1, 7):
        path = await auto.async_backup(datetime(2026, 12, day, 3, 17))
    files = sorted(Path(hass.config.path(B.FOLDER)).glob(f"{auto.prefix}*.json"))
    assert len(files) == 4 and files[-1] == path and files[0].name.endswith("2026-12-03.json")
    assert json.loads(path.read_text(encoding="utf-8"))["format"] == "proxon_control_backup"
