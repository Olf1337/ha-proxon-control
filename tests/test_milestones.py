"""Milestones: reached on the day they really were, the first look tells nothing, a new one is told once."""
from __future__ import annotations

from datetime import date, timedelta

from homeassistant.core import HomeAssistant, ServiceCall

from custom_components.proxon_control import milestones as M

from .test_integration import eid, setup


def days(n: int, start: date = date(2026, 1, 1), kwh: float = 40.0, t: float = 2.0) -> list[dict]:
    return [{"d": (start + timedelta(days=i)).isoformat(), "t": t - (i == 10) * 9, "cop": 4.0, "kwh": kwh} for i in range(n)]


def test_reached_with_their_days() -> None:
    items, nxt = M.reached(days(40), [], "2026-01-01", date(2026, 2, 15))
    by = {m["id"]: m for m in items}
    assert by["heat_1000"]["d"] == "2026-01-25"  # 25 days x 40 kWh
    assert by["days_30"]["d"] == "2026-01-30" and "days_100" not in by
    assert by["cold_-5"]["d"] == "2026-01-11" and "cold_-10" not in by
    assert by["cop_best"]["v"] == 4.0 and by["calm_30"]["d"] == "2026-01-31"
    assert "co2_500" not in by  # 40 x 0.201 - 10 x 0.363 = 4.4 kg a day: 176 kg so far
    assert nxt is not None and 0 < nxt["p"] < 1
    assert M.label(by["heat_1000"], "de") == "1.000 kWh Wärme" and M.label({"kind": "co2", "v": 500}, "en") == "500 kg CO₂ saved"
    assert M.label({"kind": "co2", "v": 5000}, "de") == "5 t CO₂ gespart" and M.label(by["cop_best"], "de") == "Bester Tag: COP 4,0"
    comfort = [{"d": (date(2026, 1, 1) + timedelta(days=i)).isoformat(), "r": {"0": [21.0, 0.5, 0.0, 0.0, 24.0]}} for i in range(31)]
    items, _ = M.reached([], comfort, None, date(2026, 2, 3))
    assert [m["id"] for m in items] == ["comfort_first"] and items[0]["v"] == "2026-01"
    assert M.reached([], [], None, date(2026, 1, 1)) == ([], {"id": "heat_1000", "kind": "heat", "v": 1000, "p": 0.0})


async def test_told_once_and_not_on_the_first_look(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to("2026-02-15 12:00:00+01:00")
    sent: list[ServiceCall] = []
    hass.services.async_register("notify", "phone", lambda call: sent.append(call))
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "report_notify": "phone"})
    c = entry.runtime_data
    c.milestones.told = None  # the first look comes with the stored days (here: put in after the start)
    c.heat.d.days = days(20)  # 800 kWh, a cold day: noted, not told
    await c.milestones.async_check()
    notes = lambda: [n for n in hass.data.get("persistent_notification", {}).values() if "milestone" in n["notification_id"]]  # noqa: E731
    assert notes() == [] and sent == []
    c.heat.d.days = days(26)  # 1,040 kWh
    await c.milestones.async_check()
    assert [n["notification_id"].rsplit("_", 2)[-2:] for n in notes()] == [["heat", "1000"]] and len(sent) == 1
    await c.milestones.async_check()
    assert len(notes()) == 1 and len(sent) == 1  # told once
    state = hass.states.get(eid(hass, "sensor", "Meilensteine"))
    assert int(state.state) == len(state.attributes["reached"]) and state.attributes["next"]["kind"]


async def test_first_look_after_an_update_tells_nothing(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to("2026-12-15 12:00:00+01:00")
    entry = await setup(hass)
    c = entry.runtime_data
    c.milestones.told = None  # as if this version had just come
    c.heat.d.days = days(300)
    await c.milestones.async_check()
    assert not any("milestone" in n["notification_id"] for n in hass.data.get("persistent_notification", {}).values())
    assert len(c.milestones.items) > 5
