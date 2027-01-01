"""Monthly report: last month's figures from the day points, sent once on the 1st (also to a phone), a button to send it now."""
from __future__ import annotations

from datetime import date, timedelta

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.proxon_control import report as R
from custom_components.proxon_control.milestones import Milestones

from .test_integration import eid, setup


def month(year: int, m: int, n: int, cop: float = 3.5, t0: float = 2.0) -> list[dict]:
    return [{"d": date(year, m, i + 1).isoformat(), "t": t0 - i % 5, "cop": cop, "kwh": 35.0, "thaw": 2} for i in range(n)]


def test_summary_of_a_month() -> None:
    s = R.summary(month(2026, 11, 30) + month(2026, 12, 3), 2026, 11)
    assert s is not None
    assert (s["n"], s["of"], s["heat"], s["power"], s["cop"], s["thaw"]) == (30, 30, 1050, 300, 3.5, 60)
    assert s["cold"] == {"t": -2.0, "d": "2026-11-05"} and s["t"] == 0.0
    assert R.summary(month(2026, 11, 6), 2026, 11) is None  # less than a week: no report
    assert R.previous_month(date(2026, 1, 1)) == (2025, 12) and R.previous_month(date(2026, 12, 1)) == (2026, 11)


def test_report_text_with_costs_gas_and_last_year() -> None:
    days = month(2025, 11, 30, cop=3.0) + month(2026, 11, 30)
    title, text = R.render(days, 2026, 11, "de", price_ct=30.0, compare_ct=12.0)
    assert title == "Proxon: November 2026"
    assert "Wärme: **1 050 kWh**" in text and "Strom: **300 kWh**, COP **3,5**" in text
    assert "Kosten: **90,00 €**, 36 € weniger als mit Gas" in text  # 1050 kWh x 12 ct = 126 € against 90 €
    assert "kältester Tag -2,0 °C am 05.11." in text and "Abtauen: 60-mal" in text
    assert "Vorjahresmonat: COP 3,0, 1 050 kWh Wärme" in text and "Aus 30 von 30 Tagen." in text and "Proxon → Rückblick" in text
    title, text = R.render(month(2026, 11, 30, cop=2.0), 2026, 11, "en", price_ct=40.0, compare_ct=8.0)
    assert title == "Proxon: November 2026" and "126 € more than with gas" in text and "Same month" not in text
    _, text = R.render([{"d": f"2026-11-{i + 1:02d}", "kwh": 10.0} for i in range(10)], 2026, 11, "en")
    assert "Power" not in text and "Outdoor" not in text  # no COP and no outdoor temperature: only the heat


async def test_sent_once_on_the_first_and_to_the_phone(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to("2026-11-20 12:00:00+01:00")
    sent: list[ServiceCall] = []
    hass.services.async_register("notify", "phone", lambda call: sent.append(call) if "November" in call.data["title"] else None)  # milestones too
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "report_notify": "phone"})
    await hass.async_block_till_done()
    entry.runtime_data.heat.d.days = month(2026, 11, 20)
    notes = lambda: [n for n in hass.data.get("persistent_notification", {}).values() if "report" in n["notification_id"]]  # noqa: E731
    assert notes() == []
    for when in ("2026-12-01 07:05:00+01:00", "2026-12-01 08:05:00+01:00", "2026-12-01 09:05:00+01:00", "2026-12-02 08:05:00+01:00"):
        freezer.move_to(when)
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)
        if when.startswith("2026-12-01 07"):
            assert notes() == [] and sent == []  # not before 8 am
    assert len(notes()) == 1 and notes()[0]["title"] == "Proxon: November 2026"
    assert len(sent) == 1 and sent[0].data["title"] == "Proxon: November 2026" and "**" not in sent[0].data["message"]


async def test_switched_off_but_the_button_still_sends(hass: HomeAssistant, device, freezer) -> None:
    freezer.move_to("2026-12-01 10:00:00+01:00")
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "monthly_report": False})
    await hass.async_block_till_done()
    button = eid(hass, "button", "MonatsberichtSenden")
    with pytest.raises(HomeAssistantError):  # no November days yet
        await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
    entry.runtime_data.heat.d.days = month(2026, 11, 30)
    async_fire_time_changed(hass, freezer.tick(timedelta(hours=1)))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert not any("report" in n["notification_id"] for n in hass.data.get("persistent_notification", {}).values())
    await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
    assert any("report" in n["notification_id"] for n in hass.data.get("persistent_notification", {}).values())


async def test_report_options(hass: HomeAssistant, device) -> None:
    hass.services.async_register("notify", "mobile_app_phone", lambda call: None)
    entry = await setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    field = next(v for k, v in result["data_schema"].schema.items() if k == "report_notify")
    assert "mobile_app_phone" in field.config["options"]
    assert "persistent_notification" not in field.config["options"]  # Home Assistant's notices: the report is there anyway
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 10, "monthly_report": False, "report_notify": "notify.mobile_app_phone"})
    assert entry.options == {"scan_interval": 10, "monthly_report": False, "report_notify": "mobile_app_phone"}
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 10, "monthly_report": True})
    assert entry.options == {"scan_interval": 10}  # on is the default: not stored
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 10, "report_notify": "notify.persistent_notification"})
    assert entry.options == {"scan_interval": 10}
    await hass.async_block_till_done(wait_background_tasks=True)  # the integration loads again


@pytest.mark.parametrize("target", ["persistent_notification", "notify.persistent_notification"])
async def test_home_assistants_own_notices_as_the_target_dont_show_it_twice(hass: HomeAssistant, device, freezer, target) -> None:
    freezer.move_to("2026-12-02 10:00:00+01:00")
    entry = await setup(hass)
    sent: list[ServiceCall] = []
    hass.services.async_register("notify", "persistent_notification", sent.append)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "report_notify": target, "monthly_report": False, "weekly_report": False})
    await hass.async_block_till_done()
    entry.runtime_data.heat.d.days = month(2026, 11, 30)
    await hass.services.async_call("button", "press", {"entity_id": eid(hass, "button", "MonatsberichtSenden")}, blocking=True)
    notes = [n for n in hass.data["persistent_notification"].values() if n["title"] == "Proxon: November 2026"]
    assert len(notes) == 1 and sent == []
    milestones = Milestones(hass, entry.runtime_data, entry)
    await milestones._tell({"id": "days_30", "kind": "days", "v": 30, "d": "2026-12-02"})
    assert sent == []
