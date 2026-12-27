"""Several units in one Home Assistant: name, page, and that every action, sentence and notice means the right one."""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.proxon_control import assist, units
from custom_components.proxon_control.const import CONF_UNIT_NAME, DOMAIN
from custom_components.proxon_control.panel import panel_config

from .test_integration import DATA, setup

FLAT = "Einliegerwohnung"


async def two(hass: HomeAssistant) -> tuple[MockConfigEntry, MockConfigEntry]:
    first = await setup(hass)
    second = await setup(hass, MockConfigEntry(domain=DOMAIN, title=FLAT, unique_id="def456",
                                               data={**DATA, "device_id": "DEF456", CONF_UNIT_NAME: FLAT}))
    return first, second


async def start(hass: HomeAssistant, step: str = "direct"):
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    return await hass.config_entries.flow.async_configure(flow["flow_id"], {"next_step_id": step})


async def test_the_only_unit_is_not_asked_for_a_name(hass: HomeAssistant, device) -> None:
    form = await start(hass)
    assert CONF_UNIT_NAME not in form["data_schema"].schema
    entry = await setup(hass)
    assert units.page_path(hass, entry) == "proxon" and units.unit_title(hass, entry) == "Proxon"
    assert units.with_unit(hass, entry, "Bericht") == "Bericht" and units.is_main(hass, entry)


async def test_adding_a_second_unit(hass: HomeAssistant, device) -> None:
    await setup(hass)
    form = await start(hass)
    assert CONF_UNIT_NAME in form["data_schema"].schema
    login = {"device_id": "DEF456", "password": "x"}
    with patch("custom_components.proxon_control.config_flow.ProxonConfigFlow._test", AsyncMock(return_value=None)) as tried:
        for name, error in (("proxon", "name_taken"), ("  !! ", "name_missing")):
            form = await hass.config_entries.flow.async_configure(form["flow_id"], {CONF_UNIT_NAME: name, **login})
            assert form["type"] is FlowResultType.FORM and form["errors"] == {CONF_UNIT_NAME: error}
        hass.data["frontend_panels"] = {"proxon-dashboard": object()}  # a dashboard at that address stays
        form = await hass.config_entries.flow.async_configure(form["flow_id"], {CONF_UNIT_NAME: "Dashboard", **login})
        assert form["errors"] == {CONF_UNIT_NAME: "name_taken"}
        hass.data.pop("frontend_panels")
        assert not tried.called  # the unit isn't bothered for a wrong name
        done = await hass.config_entries.flow.async_configure(form["flow_id"], {CONF_UNIT_NAME: f" {FLAT} ", **login})
        await hass.async_block_till_done()
        assert done["type"] is FlowResultType.CREATE_ENTRY and done["title"] == FLAT and done["data"][CONF_UNIT_NAME] == FLAT
        again = await hass.config_entries.flow.async_configure((await start(hass))["flow_id"], {CONF_UNIT_NAME: "Garage", **login})
        assert again["type"] is FlowResultType.ABORT and again["reason"] == "already_configured"
        third = await hass.config_entries.flow.async_configure((await start(hass))["flow_id"],
                                                               {CONF_UNIT_NAME: FLAT.lower(), "device_id": "X9", "password": "x"})
        assert third["errors"] == {CONF_UNIT_NAME: "name_taken"}


async def test_the_demo_beside_a_unit(hass: HomeAssistant, device) -> None:
    await setup(hass)
    form = await start(hass, "demo")
    done = await hass.config_entries.flow.async_configure(form["flow_id"], {})
    await hass.async_block_till_done()
    assert units.page_path(hass, done["result"]) == "proxon-demo" and units.unit_title(hass, done["result"]) == "Proxon Demo"


async def test_names_pages_and_devices(hass: HomeAssistant, device) -> None:
    first, second = await two(hass)
    assert [units.page_path(hass, e) for e in (first, second)] == ["proxon", "proxon-einliegerwohnung"]
    assert [units.is_main(hass, e) for e in (first, second)] == [True, False]
    a, b = panel_config(hass, first), panel_config(hass, second)
    assert (a["unit"], b["unit"]) == ("Proxon", FLAT) and a["entry_id"] == first.entry_id
    assert a["entities"] and not set(a["entities"].values()) & set(b["entities"].values())
    assert all(".einliegerwohnung_" in e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), second.entry_id))
    assert all(".proxon_" in e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), first.entry_id))
    assert units.with_unit(hass, second, "Bericht") == f"Bericht ({FLAT})"
    devices = dr.async_get(hass)
    devices.async_update_device(first.runtime_data.device_id, name_by_user="Haupthaus")
    assert units.unit_title(hass, first) == "Haupthaus" and units.page_path(hass, first) == "proxon"


async def test_two_units_without_a_name(hass: HomeAssistant, device) -> None:
    """Set up before a second unit was asked for its name: both keep working, each with a page."""
    first = await setup(hass)
    second = await setup(hass, MockConfigEntry(domain=DOMAIN, title="Proxon def456", unique_id="def456", data=DATA))
    assert units.page_path(hass, first) == "proxon" and units.page_path(hass, second) == f"proxon-{second.entry_id[-6:].lower()}"
    assert units.unit_title(hass, second) == "Proxon def456"


async def test_actions_never_reach_the_wrong_unit(hass: HomeAssistant, device) -> None:
    first, second = await two(hass)
    with patch.object(first.runtime_data.quick, "async_run", AsyncMock()) as one, patch.object(second.runtime_data.quick, "async_run", AsyncMock()) as other:
        await hass.services.async_call(DOMAIN, "run_quick_action", {"action": 1, "config_entry_id": second.entry_id}, blocking=True)
        assert other.called and not one.called
        with pytest.raises(ServiceValidationError):  # which one?
            await hass.services.async_call(DOMAIN, "run_quick_action", {"action": 1}, blocking=True)
        await hass.config_entries.async_unload(second.entry_id)
        with pytest.raises(ServiceValidationError):  # the other one is only not there right now
            await hass.services.async_call(DOMAIN, "run_quick_action", {"action": 1}, blocking=True)
        assert not one.called


async def test_removing_the_first_unit(hass: HomeAssistant, device) -> None:
    first, second = await two(hass)
    await hass.config_entries.async_remove(first.entry_id)
    await hass.async_block_till_done()
    assert units.is_main(hass, second) and units.page_path(hass, second) == "proxon-einliegerwohnung"
    assert second.state is config_entries.ConfigEntryState.LOADED


async def test_notices_name_the_unit(hass: HomeAssistant, device) -> None:
    _, second = await two(hass)
    from custom_components.proxon_control.repairs_watch import update_issues

    update_issues(hass, second, {**second.runtime_data.data, "UhrAbweichung": 40.0})
    issue = ir.async_get(hass).async_get_issue(DOMAIN, f"clock_drift_{second.entry_id}")
    assert issue is not None and issue.translation_placeholders["unit"] == FLAT


async def test_sentences_mean_one_unit(hass: HomeAssistant, device) -> None:
    """Home Assistant carries out every sentence that matches: the two units' sentences must not overlap."""
    hassil = pytest.importorskip("hassil")  # Home Assistant's own matcher (requirements_test.txt)

    first, second = await two(hass)
    data: dict = {"language": "de", "intents": {}, "lists": {"level": {"wildcard": True}}}
    for unit, entry in (("first", first), ("second", second)):
        for kind, sentences in assist.SENTENCES["de"].items():
            data["intents"][f"{unit}_{kind}"] = {"data": [{"sentences": assist.for_unit(hass, entry, "de", sentences)}]}
        quick = assist.quick_sentences([{"id": "a1", "name": "Kochen"}], "de")
        said = [s for lang, kind, _, sentences in quick if kind == "on" for s in assist.for_unit(hass, entry, lang, sentences)]
        data["intents"][f"{unit}_quick"] = {"data": [{"sentences": said}]}
    intents = hassil.Intents.from_dict(data)

    def heard(text: str) -> set[str]:
        out = set()
        for r in hassil.recognize_all(text, intents):
            entry = first if r.intent.name.startswith("first") else second
            level = r.entities.get("level")
            if level is None or not assist.names_another(hass, entry, level.text):
                out.add(r.intent.name)
        return out

    assert heard("Partymodus an") == {"first_party_on"}
    assert heard("Partymodus an in der Einliegerwohnung") == {"second_party_on"}
    assert heard("starte Kochen") == {"first_quick"}
    assert heard("starte Kochen in der Einliegerwohnung") == {"second_quick"}
    assert heard("Lüftung auf Stufe 3") == {"first_level"}
    assert heard("Lüftung auf Stufe 3 in der Einliegerwohnung") == {"second_level"}
    assert heard("wie lange kann ich noch duschen") == {"first_shower"}


async def test_look_of_one_unit(hass: HomeAssistant, device) -> None:
    from custom_components.proxon_control.look import ws_set_look

    first, second = await two(hass)
    connection = MagicMock()
    connection.user.is_admin = True
    ws_set_look(hass, connection, {"id": 1, "type": "proxon_control/look", "entry_id": second.entry_id, "look": "desk"})
    await hass.async_block_till_done()
    assert second.options.get("panel_look") == "desk" and "panel_look" not in first.options


async def test_renaming_under_configure(hass: HomeAssistant, device) -> None:
    """The name shown changes at once; address and entity ids stay, an empty field brings back the usual name."""
    first = await setup(hass)
    form = await hass.config_entries.options.async_init(first.entry_id)
    assert "unit_title" not in form["data_schema"].schema  # the only unit is simply "Proxon"
    hass.config_entries.options.async_abort(form["flow_id"])
    second = await setup(hass, MockConfigEntry(domain=DOMAIN, title=FLAT, unique_id="def456", data={**DATA, CONF_UNIT_NAME: FLAT}))
    before = panel_config(hass, second)["entities"]

    async def rename(entry: MockConfigEntry, name: str) -> dict:
        form = await hass.config_entries.options.async_init(entry.entry_id)
        shown = next(k for k in form["data_schema"].schema if k == "unit_title")
        assert shown.description == {"suggested_value": units.unit_title(hass, entry)}
        done = await hass.config_entries.options.async_configure(form["flow_id"], {"unit_title": name, "scan_interval": 30, "mode": "auto"})
        await hass.async_block_till_done()
        return done

    assert (await rename(first, " Haupthaus "))["type"] is FlowResultType.CREATE_ENTRY
    assert (await rename(second, "Oma"))["type"] is FlowResultType.CREATE_ENTRY
    assert [units.unit_title(hass, e) for e in (first, second)] == ["Haupthaus", "Oma"]
    assert [units.page_path(hass, e) for e in (first, second)] == ["proxon", "proxon-einliegerwohnung"]
    assert panel_config(hass, second)["entities"] == before and panel_config(hass, second)["unit"] == "Oma"
    assert any("oma" in s for s in assist.for_unit(hass, second, "de", ["x"]))
    for name, error in (("haupthaus", "name_taken"), ("!!", "name_missing")):
        assert (await rename(second, name))["errors"] == {"unit_title": error}
    await rename(second, "")
    assert units.unit_title(hass, second) == FLAT and "unit_title" not in second.options


async def test_renaming_in_home_assistant(hass: HomeAssistant, device) -> None:
    """"Rename" in the list of integrations, or the device's name: taken over at once; the only unit stays "Proxon"."""
    first = await setup(hass)
    hass.config_entries.async_update_entry(first, title="Haupt")
    await hass.async_block_till_done()
    assert units.unit_title(hass, first) == "Proxon"
    second = await setup(hass, MockConfigEntry(domain=DOMAIN, title=FLAT, unique_id="def456", data={**DATA, CONF_UNIT_NAME: FLAT}))
    assert units.unit_title(hass, first) == "Haupt"
    loaded = second.runtime_data
    hass.config_entries.async_update_entry(second, title="Oma")
    await hass.async_block_till_done()
    assert units.unit_title(hass, second) == "Oma" and second.runtime_data is not loaded
    loaded = second.runtime_data
    hass.config_entries.async_update_entry(second, options={**second.options, "fixed_price": 30.0})
    await hass.async_block_till_done()
    assert second.runtime_data is loaded  # something else changed: not loaded again for the name
    hass.config_entries.async_update_entry(second, title=FLAT)
    await hass.async_block_till_done()
    dr.async_get(hass).async_update_device(second.runtime_data.device_id, name_by_user="Unten")
    await hass.async_block_till_done()
    assert units.unit_title(hass, second) == "Unten" and second.state is config_entries.ConfigEntryState.LOADED
