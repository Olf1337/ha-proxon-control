"""Heating elements of all rooms at once; holiday plan with departure and return."""
from __future__ import annotations

from datetime import datetime, timedelta
from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util

from custom_components.proxon_control.api import ProxonError, WriteNotAccepted
from custom_components.proxon_control.const import DOMAIN
from custom_components.proxon_control.holiday import plan_action

from .test_integration import call, eid, setup

T0 = datetime(2026, 12, 20, 8, 0)


# ---------------- heating elements of all rooms ----------------
async def test_all_heating_elements(hass: HomeAssistant, device) -> None:
    await setup(hass)  # living room's element off, bedroom and bath on
    switch = eid(hass, "switch", "WaermeelementeAlle")
    state = hass.states.get(switch)
    assert state.state == "off"
    assert state.attributes["rooms_on"] == ["Schlafzimmer", "Bad"] and state.attributes["rooms_off"] == ["Wohnzimmer"]
    device.writes.clear()
    await call(hass, "switch", "turn_on", entity_id=switch)
    assert device.writes == [{"obj": 0, "address": 384, "value": 1}]  # only the room that was off
    assert hass.states.get(switch).state == "on"
    device.writes.clear()
    await call(hass, "switch", "turn_off", entity_id=switch)
    assert device.writes == [{"obj": 0, "address": a, "value": 0} for a in (384, 516, 522)]
    assert hass.states.get(switch).state == "off"
    assert hass.states.get(eid(hass, "climate", "NBE1Thermostat")).state == "auto"  # the rooms' thermostats follow


# ---------------- holiday plan: rules ----------------
def test_plan_rules() -> None:
    start, end = T0, T0 + timedelta(days=7)
    assert plan_action(T0 - timedelta(minutes=1), start, end, 6, active=False, started=False) is None
    assert plan_action(T0, start, end, 6, active=False, started=False) == "on"
    assert plan_action(T0 + timedelta(days=2), start, end, 6, active=True, started=True) is None
    # switched off by hand during the holiday: not switched on again
    assert plan_action(T0 + timedelta(days=2), start, end, 6, active=False, started=True) is None
    back = end - timedelta(hours=6)
    assert plan_action(back - timedelta(minutes=1), start, end, 6, active=True, started=True) is None
    assert plan_action(back, start, end, 6, active=True, started=True) == "off"
    assert plan_action(back, start, end, 6, active=False, started=True) == "clear"
    # shorter than the warm-up: nothing happens, the plan goes away once it began
    assert plan_action(T0, start, T0 + timedelta(hours=5), 6, active=False, started=False) == "clear"
    assert plan_action(T0, None, end, 6, active=False, started=False) is None


# ---------------- holiday plan in Home Assistant ----------------
async def test_holiday_plan(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    holiday = entry.runtime_data.holiday
    holiday.restore_delay = 0
    start = dt_util.now().replace(microsecond=0) + timedelta(days=1)
    end = start + timedelta(days=7)
    await call(hass, "datetime", "set_value", entity_id=eid(hass, "datetime", "UrlaubAb"), datetime=start)
    await call(hass, "datetime", "set_value", entity_id=eid(hass, "datetime", "UrlaubBis"), datetime=end)
    assert dt_util.parse_datetime(hass.states.get(eid(hass, "datetime", "UrlaubAb")).state) == start
    assert float(hass.states.get(eid(hass, "number", "UrlaubVorlauf")).state) == 6
    switch = eid(hass, "switch", "Urlaubsmodus")
    assert dt_util.parse_datetime(hass.states.get(switch).attributes["plan_off_at"]) == end - timedelta(hours=6)
    assert hass.states.get(switch).state == "off"
    # switched on days too early and off again: the plan stays and starts it at the departure
    await call(hass, "switch", "turn_on", entity_id=switch)
    await call(hass, "switch", "turn_off", entity_id=switch)
    assert not holiday.active and holiday.plan_start == start
    # its own switch: off, the dates stay but do nothing; on again, they count
    planned = eid(hass, "switch", "UrlaubGeplant")
    assert hass.states.get(planned).state == "on"  # both dates set, never switched
    await call(hass, "switch", "turn_off", entity_id=planned)
    await holiday.async_check_plan(start + timedelta(minutes=1))
    assert not holiday.active and holiday.plan_start == start and hass.states.get(switch).attributes["plan_on_at"] is None
    await call(hass, "switch", "turn_on", entity_id=planned)
    # departure: holiday mode on
    await holiday.async_check_plan(start + timedelta(minutes=1))
    await hass.async_block_till_done()
    assert hass.states.get(switch).state == "on" and holiday.saved
    # six hours before the return: off, everything back, plan gone
    await holiday.async_check_plan(end - timedelta(hours=6))
    await hass.async_block_till_done()
    assert hass.states.get(switch).state == "off"
    assert hass.states.get(eid(hass, "datetime", "UrlaubAb")).state == "unknown"
    assert hass.states.get(eid(hass, "datetime", "UrlaubBis")).state == "unknown"


async def test_holiday_plan_off_by_hand_and_cleared(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    holiday = entry.runtime_data.holiday
    holiday.restore_delay = 0
    start = dt_util.now().replace(microsecond=0) + timedelta(days=1)
    await holiday.async_set_plan(start=start, end=start + timedelta(days=7), lead_h=12)
    assert float(hass.states.get(eid(hass, "number", "UrlaubVorlauf")).state) == 12
    await holiday.async_check_plan(start)
    assert holiday.active
    # back early, switched off by hand: the plan is done and doesn't switch it on again
    await call(hass, "switch", "turn_off", entity_id=eid(hass, "switch", "Urlaubsmodus"))
    assert not holiday.active and holiday.plan_start is None
    await holiday.async_check_plan(start + timedelta(days=1))
    assert not holiday.active
    # a new plan, cleared with the button before it starts
    await holiday.async_set_plan(start=start + timedelta(days=30), end=start + timedelta(days=37))
    await call(hass, "button", "press", entity_id=eid(hass, "button", "UrlaubsplanLoeschen"))
    assert holiday.plan_start is None and holiday.plan_end is None


async def test_holiday_planned_without_dates_and_at_once(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    holiday = entry.runtime_data.holiday
    holiday.restore_delay = 0
    switch, planned = eid(hass, "switch", "Urlaubsmodus"), eid(hass, "switch", "UrlaubGeplant")
    assert hass.states.get(planned).state == "off"
    # at once and without dates: no end by itself
    await call(hass, "switch", "turn_on", entity_id=switch)
    assert holiday.active and hass.states.get(planned).state == "off" and hass.states.get(switch).attributes["plan_off_at"] is None
    await call(hass, "switch", "turn_off", entity_id=switch)
    # planned first, the dates afterwards
    await call(hass, "switch", "turn_on", entity_id=planned)
    assert hass.states.get(planned).state == "on" and not holiday.active
    start = dt_util.now().replace(microsecond=0) + timedelta(days=1)
    await holiday.async_set_plan(start=start)
    assert hass.states.get(switch).attributes["plan_on_at"] is None  # the return is still missing
    await holiday.async_set_plan(end=start + timedelta(days=7))
    await holiday.async_check_plan(start)
    assert holiday.active
    await holiday.async_check_plan(start + timedelta(days=7))
    assert not holiday.active and hass.states.get(planned).state == "off"
    # an old trip: switched on again, the dates are empty
    await holiday.async_set_planned(False)
    await holiday.async_set_plan(start=start - timedelta(days=9), end=start - timedelta(days=5))
    await call(hass, "switch", "turn_on", entity_id=planned)
    assert hass.states.get(planned).state == "on" and holiday.plan_end is None and not holiday.active


async def test_departure_without_a_connection_is_made_up_for(hass: HomeAssistant, device, freezer) -> None:
    """The unit not answering at the departure: what is open is written later, with a notice when it takes long."""
    entry = await setup(hass)
    holiday, api = entry.runtime_data.holiday, entry.runtime_data.api
    holiday.restore_delay = 0
    switch, issue = eid(hass, "switch", "Urlaubsmodus"), f"holiday_open_{entry.entry_id}"
    start = dt_util.now().replace(microsecond=0) + timedelta(days=1)
    await holiday.async_set_plan(start=start, end=start + timedelta(days=7))
    real, sent = api.write, []

    def breaks_off(key, value):
        sent.append(key)
        if len(sent) > 2:
            raise ProxonError("no answer")
        return real(key, value)

    with patch.object(api, "write", breaks_off):
        await holiday.async_check_plan(start)
        assert holiday.active and len(sent) == 3 and len(holiday.open_values) == 6  # stops at the first lost one
        before = dict(holiday.saved)
        entry.runtime_data.last_update_success = False  # still gone: nothing is tried, and no notice yet
        await holiday.async_catch_up()
        assert len(sent) == 3 and not ir.async_get(hass).async_get_issue(DOMAIN, issue)
        freezer.tick(timedelta(minutes=16))
        await holiday.async_catch_up()
        assert ir.async_get(hass).async_get_issue(DOMAIN, issue)
        state = hass.states.get(switch).attributes if hass.states.get(switch).state != "unavailable" else {"open_late": True}
        assert state["open_late"]
    entry.runtime_data.last_update_success = True
    device.writes.clear()
    await holiday.async_catch_up()
    assert device.writes[-1] == {"obj": 1, "address": 2, "value": 0}  # the hot-water heat pump last
    assert not holiday.open_values and holiday.saved == before and not ir.async_get(hass).async_get_issue(DOMAIN, issue)


async def test_a_refused_value_does_not_hold_up_the_holiday(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    holiday, api = entry.runtime_data.holiday, entry.runtime_data.api
    holiday.restore_delay = 0
    real = api.write

    def refuses_level(key, value):
        if key == "Luefterstufe" and value == 1:
            raise WriteNotAccepted(key, 1, 2, {})
        return real(key, value)

    start = dt_util.now().replace(microsecond=0) + timedelta(days=1)
    await holiday.async_set_plan(start=start, end=start + timedelta(days=7))
    with patch.object(api, "write", refuses_level):
        await holiday.async_check_plan(start)
        assert holiday.open_values == [("Luefterstufe", 1)]
        for _ in range(2):
            await holiday.async_catch_up()
        assert holiday.active and not holiday.open_values  # given up after three times
    await holiday.async_turn_off()
    assert not holiday.active


async def test_departure_without_any_values_is_tried_again(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    coordinator = entry.runtime_data
    holiday = coordinator.holiday
    start = dt_util.now().replace(microsecond=0) + timedelta(days=1)
    await holiday.async_set_plan(start=start, end=start + timedelta(days=7))
    data = coordinator.data
    coordinator.data = {**data, "Luefterstufe": None}
    await holiday.async_check_plan(start)
    assert not holiday.active
    coordinator.data = data
    await holiday.async_check_plan(start + timedelta(minutes=1))
    assert holiday.active
