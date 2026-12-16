"""The floors of the rooms, functions that need a sensor, and what is left of the ready-made dashboard removed in 2.0 (a
notice for a dashboard an earlier version made, the pictures of earlier versions)."""
from __future__ import annotations

from homeassistant.core import HomeAssistant
import pytest

from custom_components.proxon_control import panel as P
from custom_components.proxon_control.const import DOMAIN
from custom_components.proxon_control.entity import guess_floor

from .test_integration import call, eid, make_entry, setup


def test_floor_guess() -> None:
    names = ("Schlafzimmer", "Kinderzimmer 2", "Bad oben", "Eltern", "Bedroom", "Wohnzimmer", "Küche", "Gäste-WC", "Bad", "Büro")
    assert [guess_floor(n) for n in names] == [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]


async def test_switching_on_without_a_sensor_is_refused(hass: HomeAssistant, device) -> None:
    """Without the sensor it needs, a function isn't switched on (it would be on and never heat): a message says where to
    choose the sensor. With a fixed electricity price there are no cheap hours."""
    from homeassistant.exceptions import ServiceValidationError

    entry = await setup(hass)
    solar, cheap = eid(hass, "switch", "SolarWarmwasser"), eid(hass, "switch", "PreisWarmwasser")
    assert "status" not in hass.states.get(solar).attributes  # off: just "off"
    with pytest.raises(ServiceValidationError) as err:
        await call(hass, "switch", "turn_on", entity_id=solar)
    assert err.value.translation_key == "solar_needs_sensor"
    with pytest.raises(ServiceValidationError) as err:
        await call(hass, "switch", "turn_on", entity_id=cheap)
    assert err.value.translation_key == "price_needs_sensor"
    assert hass.states.get(solar).state == "off" and hass.states.get(cheap).state == "off"
    hass.config_entries.async_update_entry(entry, options={**entry.options, "fixed_price": 32.5, "price_sensor": "sensor.preis"})
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError) as err:
        await call(hass, "switch", "turn_on", entity_id=eid(hass, "switch", "PreisWarmwasser"))
    assert err.value.translation_key == "price_fixed"


async def test_status_is_right_from_the_start(hass: HomeAssistant, device, hass_storage) -> None:
    """Functions that were on before a restart show their status at once, not "off" until the next query."""
    entry = make_entry()
    hass_storage[f"{DOMAIN}.{entry.entry_id}.energy"] = {
        "version": 1, "key": f"{DOMAIN}.{entry.entry_id}.energy", "data": {"settings": {"solar_on": True}, "state": {}},
    }
    await setup(hass, entry)
    assert hass.states.get(eid(hass, "switch", "SolarWarmwasser")).attributes["status"] == "no_source"


async def test_indoor_average(hass: HomeAssistant, device) -> None:
    await setup(hass)
    state = hass.states.get(eid(hass, "sensor", "RaumMittel"))
    assert float(state.state) == round((22.5 + 21.0 + 19.0) / 3, 2) and state.attributes["rooms"] == 3
    assert state.attributes["unit_of_measurement"] == "°C"


def test_basement_by_name() -> None:
    assert [guess_floor(n) for n in ("Keller", "Hobbyraum", "UG Werkstatt", "Schlafen", "Wohnen", "Basement")] == [-1, -1, -1, 1, 0, -1]


def test_room_chosen_for_both_floors_counts_as_upstairs() -> None:
    """A room in both lists of the options (upper floor and basement) is listed upstairs."""
    from custom_components.proxon_control.entity import room_floors

    data = {f"NBE{n}name": name for n, name in ((1, "Arbeitszimmer"), (2, "Hobbyraum"), (3, "Schlafen"))}
    both = {"upper_floor_rooms": ["1"], "basement_rooms": ["1", "2"]}
    assert room_floors(both, data, [1, 2, 3]) == [1, -1, 0]  # 1 in both: upstairs; 3 not chosen upstairs: ground floor
    # without a choice the names decide; a basement name wins over an upstairs one
    assert room_floors({}, data, [1, 2, 3]) == [0, -1, 1]
    assert room_floors({}, {"NBE1name": "Kinderzimmer Keller"}, [1]) == [-1]


async def test_pictures_of_earlier_versions_are_removed(hass: HomeAssistant, device) -> None:
    """The dashboard pictures were removed in 1.0: their entities and their light/dark option go at the next start."""
    from homeassistant.helpers import entity_registry as er

    entry = make_entry()
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options={"picture_theme": "dark", "scan_interval": 10})
    reg = er.async_get(hass)
    old = reg.async_get_or_create("image", DOMAIN, f"{entry.unique_id}_BildAnlage", config_entry=entry)
    await setup(hass, entry)
    assert reg.async_get(old.entity_id) is None
    assert not [e for e in er.async_entries_for_config_entry(reg, entry.entry_id) if e.domain == "image"]
    assert entry.options == {"scan_interval": 10}


async def test_floors_in_the_options(hass: HomeAssistant, device) -> None:
    """Upper floor and basement: guessed from the names, chosen in the options; the page "Proxon" shows the rooms by them.
    The house photo of the old dashboard is no longer an option."""
    entry = await setup(hass)  # rooms Wohnzimmer (0), Schlafzimmer (1), Bad (4)
    floors = lambda: {r["n"]: r["floor"] for r in P.panel_config(hass, entry)["rooms"]}  # noqa: E731
    assert floors() == {0: 0, 1: 1, 4: 0}  # guessed: the bedroom lies upstairs
    result = await hass.config_entries.options.async_init(entry.entry_id)
    fields = {str(k): k for k in result["data_schema"].schema}
    assert fields["upper_floor_rooms"].description["suggested_value"] == ["1"] and "house_photo" not in fields
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 10, "upper_floor_rooms": [], "basement_rooms": ["4"]})
    await hass.async_block_till_done()
    assert entry.options == {"scan_interval": 10, "upper_floor_rooms": [], "basement_rooms": ["4"]}
    assert floors() == {0: 0, 1: 0, 4: -1}
    # choosing just what was guessed keeps nothing extra: the guess follows renamed rooms
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 10, "upper_floor_rooms": ["1"], "basement_rooms": []})
    await hass.async_block_till_done()
    assert entry.options == {"scan_interval": 10}


async def test_old_dashboard_gets_a_notice_and_no_action(hass: HomeAssistant, device, hass_ws_client) -> None:
    """2.0 no longer has the action "Create dashboard"; a dashboard an earlier version made gets a notice under Repairs (it
    is no longer updated) until it is deleted."""
    from homeassistant.helpers import issue_registry as ir
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, "lovelace", {})
    await setup(hass)
    assert not hass.services.has_service(DOMAIN, "create_dashboard")
    issues = ir.async_get(hass)
    assert issues.async_get_issue(DOMAIN, P.DEPRECATED_ISSUE) is None  # no dashboard: nothing to say
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "lovelace/dashboards/create", "url_path": "proxon-dashboard", "title": "Proxon Control"})
    assert (await client.receive_json())["success"]
    P.async_dashboard_notice(hass)
    issue = issues.async_get_issue(DOMAIN, P.DEPRECATED_ISSUE)
    assert issue and issue.severity is ir.IssueSeverity.WARNING and issue.translation_placeholders == {"url": "/proxon-dashboard"}
    await client.send_json_auto_id({"type": "lovelace/dashboards/list"})
    board = next(b for b in (await client.receive_json())["result"] if b["url_path"] == "proxon-dashboard")
    await client.send_json_auto_id({"type": "lovelace/dashboards/delete", "dashboard_id": board["id"]})
    assert (await client.receive_json())["success"]
    P.async_dashboard_notice(hass)
    assert issues.async_get_issue(DOMAIN, P.DEPRECATED_ISSUE) is None
