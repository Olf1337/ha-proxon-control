"""The "Proxon" page in the sidebar: registered with this unit's entities and rooms, removed with the entry."""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.config_entries import ConfigEntryDisabler
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.proxon_control import panel as P

from .test_integration import eid, setup


async def test_panel_config(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    config = P.panel_config(hass, entry)
    entities = config["entities"]
    assert entities["T1Zuluft"] == eid(hass, "sensor", "T1Zuluft")
    assert entities["Intensivlueftung"] == eid(hass, "switch", "Intensivlueftung")
    assert entities["NBE4Thermostat"] == eid(hass, "climate", "NBE4Thermostat")
    assert entities["Urlaubsmodus"] == eid(hass, "switch", "Urlaubsmodus")
    # rooms with their floor: living room and bath downstairs, bedroom upstairs (guessed from the names)
    assert config["rooms"] == [{"n": 0, "floor": 0}, {"n": 1, "floor": 1}, {"n": 4, "floor": 0}]
    assert config["device_id"] == entry.runtime_data.device_id and config["device_id"]
    assert config["price"] is None  # no fixed tariff: costs from the cost sensors


async def test_a_co2_sensor_of_the_house(hass: HomeAssistant, device) -> None:
    """Chosen for a unit without a CO₂ sensor, it is shown in its place; a unit that measures CO₂ itself keeps its own value."""
    async def fields() -> set[str]:
        result = await hass.config_entries.options.async_init(entry.entry_id)
        hass.config_entries.options.async_abort(result["flow_id"])
        return {str(k) for k in result["data_schema"].schema}

    device.raw[(False, 0, 21)] = 0
    entry = await setup(hass)
    config = P.panel_config(hass, entry)
    assert "CurrentCO2" not in config["entities"] and config["co2_sensor"] is None and "co2_sensor" in await fields()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 10, "co2_sensor": "sensor.flur_co2"})
    await hass.async_block_till_done()
    assert entry.options["co2_sensor"] == "sensor.flur_co2"
    config = P.panel_config(hass, entry)
    assert config["entities"]["CurrentCO2"] == config["co2_sensor"] == "sensor.flur_co2" and "GrenzwertCO2" not in config["entities"]

    device.raw[(False, 0, 21)] = 650
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    config = P.panel_config(hass, entry)
    assert config["entities"]["CurrentCO2"] == eid(hass, "sensor", "CurrentCO2") and config["co2_sensor"] is None
    assert "co2_sensor" not in await fields()

    device.raw[(False, 0, 21)] = 0  # the unit's sensor is gone, its old entity still registered: the house's one again
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert eid(hass, "sensor", "CurrentCO2") and P.panel_config(hass, entry)["entities"]["CurrentCO2"] == "sensor.flur_co2"


async def test_panel_registered_and_removed(hass: HomeAssistant, device) -> None:
    hass.config.components.add("frontend")
    with patch("homeassistant.components.panel_custom.async_register_panel", new=AsyncMock()) as register, \
         patch("homeassistant.components.frontend.async_remove_panel") as remove, \
         patch.object(P, "_async_serve_files", new=AsyncMock()) as serve, patch.object(hass, "http", MagicMock()), \
         patch("homeassistant.components.frontend.add_extra_js_url") as extra:
        entry = await setup(hass)
        register.assert_awaited_once()
        kwargs = register.await_args.kwargs
        assert kwargs["frontend_url_path"] == "proxon" and kwargs["webcomponent_name"] == "proxon-panel"
        assert kwargs["sidebar_title"] == "Proxon" and kwargs["require_admin"] is False
        assert kwargs["module_url"].startswith("/proxon_control_static/proxon-panel.js?v=")
        assert kwargs["module_url"].endswith(P._fingerprint()) and len(P._fingerprint()) == 10  # changes with the script
        assert kwargs["config"]["version"]
        assert kwargs["config"]["build"].endswith(P._fingerprint())  # an open page reloads when this changes
        # the dashboard card: one script for every page, once per run
        card, old = [c.args[1] for c in extra.call_args_list]
        assert card.startswith("/proxon_control_static/proxon-card.js?v=") and card.endswith(P._fingerprint("proxon-card"))
        assert old.startswith("/proxon_control_static/proxon-room-card.js?v=")  # the room card's name up to 2.4.0
        assert kwargs["config"]["entities"]["T3Frischluft"] == eid(hass, "sensor", "T3Frischluft")
        serve.assert_awaited_once()
        # the page is refreshed on a reload (entity IDs may change), the files are served once
        assert await hass.config_entries.async_reload(entry.entry_id)
        assert register.await_count == 2 and serve.await_count == 1 and extra.call_count == 2
        remove.reset_mock()
        # only unloaded (as in a reload): the page stays, an open one would go blank; gone with the entry
        assert await hass.config_entries.async_unload(entry.entry_id)
        remove.assert_not_called()
        await hass.config_entries.async_remove(entry.entry_id)
        remove.assert_called_once_with(hass, "proxon", warn_if_unknown=False)


async def test_the_old_name_of_the_room_card_is_left_to_the_modbus_integration(hass: HomeAssistant, device) -> None:
    """Its room card has the same name and is used on its own page: whichever loaded first would win."""
    MockConfigEntry(domain="proxon").add_to_hass(hass)
    hass.config.components.add("frontend")
    with patch("homeassistant.components.panel_custom.async_register_panel", new=AsyncMock()), \
         patch("homeassistant.components.frontend.async_remove_panel"), \
         patch.object(P, "_async_serve_files", new=AsyncMock()), patch.object(hass, "http", MagicMock()), \
         patch("homeassistant.components.frontend.add_extra_js_url") as extra:
        await setup(hass)
        assert [c.args[1].split("?")[0] for c in extra.call_args_list] == ["/proxon_control_static/proxon-card.js"]


async def test_panel_gone_while_the_entry_is_disabled(hass: HomeAssistant, device) -> None:
    hass.config.components.add("frontend")
    with patch("homeassistant.components.panel_custom.async_register_panel", new=AsyncMock()), \
         patch("homeassistant.components.frontend.async_remove_panel") as remove, \
         patch.object(P, "_async_serve_files", new=AsyncMock()), patch.object(hass, "http", MagicMock()), \
         patch("homeassistant.components.frontend.add_extra_js_url"):
        entry = await setup(hass)
        remove.reset_mock()
        await hass.config_entries.async_set_disabled_by(entry.entry_id, ConfigEntryDisabler.USER)
        await hass.async_block_till_done()
        remove.assert_called_once_with(hass, "proxon", warn_if_unknown=False)


async def test_no_panel_without_the_web_interface(hass: HomeAssistant, device) -> None:
    with patch("homeassistant.components.panel_custom.async_register_panel", new=AsyncMock()) as register:
        await setup(hass)
    register.assert_not_awaited()


async def test_files_are_served(hass: HomeAssistant) -> None:
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    await P._async_serve_files(hass)
    static = hass.http.async_register_static_paths.await_args.args[0][0]
    assert static.url_path == "/proxon_control_static" and static.path.endswith("frontend")


def test_panel_script_is_shipped() -> None:
    script = (P.FRONTEND_DIR / "proxon-panel.js").read_text(encoding="utf-8")
    assert 'customElements.define("proxon-panel"' in script
    # every entity the page reads is one the integration has (by its unique-id suffix)
    for key in ("T1Zuluft", "T3Frischluft", "T4Fortluft", "T7Abluft", "DrehzahlZuluft", "DrehzahlAbluft", "Intensivlueftung",
                "WarmwasserLadezustand", "WarmwasserDuschminuten", "SollWassertemperatur", "Urlaubsmodus", "SolarWarmwasser"):
        assert f'"{key}"' in script
