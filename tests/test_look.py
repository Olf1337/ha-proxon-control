"""The page's look, chosen on the page itself (Settings → Look) instead of the integration's options."""
from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.proxon_control import panel as P

from .test_integration import setup


async def test_the_page_changes_its_look(hass: HomeAssistant, device, hass_ws_client) -> None:
    entry = await setup(hass)
    assert P.panel_config(hass, entry)["look"] == "soft"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "desk"})
    assert (await client.receive_json())["result"]["look"] == "desk" and entry.options["panel_look"] == "desk"
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "tiles"})
    msg = await client.receive_json()
    assert msg["success"] and msg["result"] == {"look": "tiles", "accent": "green", "rooms_size": "normal", "tiles": {"layout": "row", "size": "medium", "accent": "amber"}}
    assert entry.options["panel_look"] == "tiles"
    await client.send_json_auto_id({"type": "proxon_control/look", "tiles_layout": "grid", "tiles_size": "large", "tiles_accent": "blue"})
    msg = await client.receive_json()
    assert msg["result"]["tiles"] == {"layout": "grid", "size": "large", "accent": "blue"}
    assert P.panel_config(hass, entry)["tiles"] == {"layout": "grid", "size": "large", "accent": "blue"}
    # back to the defaults: nothing of it is kept in the options
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "soft", "tiles_layout": "row", "tiles_size": "medium", "tiles_accent": "amber"})
    assert (await client.receive_json())["success"]
    assert not any(k == "panel_look" or k.startswith("tiles_") for k in entry.options)


async def test_the_relief_has_a_colour(hass: HomeAssistant, device, hass_ws_client) -> None:
    entry = await setup(hass)
    assert P.panel_config(hass, entry)["accent"] == "green"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "relief_accent": "rose"})
    assert (await client.receive_json())["result"]["accent"] == "rose" and entry.options["relief_accent"] == "rose"
    assert P.panel_config(hass, entry)["accent"] == "rose"
    await client.send_json_auto_id({"type": "proxon_control/look", "relief_accent": "pink"})
    assert not (await client.receive_json())["success"] and entry.options["relief_accent"] == "rose"
    await client.send_json_auto_id({"type": "proxon_control/look", "relief_accent": "green"})  # the default is not stored
    assert (await client.receive_json())["success"] and "relief_accent" not in entry.options


async def test_the_rooms_as_lines(hass: HomeAssistant, device, hass_ws_client) -> None:
    entry = await setup(hass)
    assert P.panel_config(hass, entry)["rooms_size"] == "normal"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "rooms_size": "compact"})
    assert (await client.receive_json())["result"]["rooms_size"] == "compact" and entry.options["rooms_size"] == "compact"
    assert P.panel_config(hass, entry)["rooms_size"] == "compact"
    await client.send_json_auto_id({"type": "proxon_control/look", "rooms_size": "tiny"})
    assert not (await client.receive_json())["success"] and entry.options["rooms_size"] == "compact"
    await client.send_json_auto_id({"type": "proxon_control/look", "rooms_size": "normal"})  # the default is not stored
    assert (await client.receive_json())["success"] and "rooms_size" not in entry.options


async def test_the_registered_page_carries_the_new_look(hass: HomeAssistant, device, hass_ws_client) -> None:
    """A page opened later starts with the new look: the page registered in the frontend is changed in place."""
    entry = await setup(hass)

    class Panel:
        config = {"look": "soft", "tiles": {}, "_panel_custom": {"name": "proxon-panel"}}

    hass.data["frontend_panels"] = {"proxon": Panel}
    hass.data[P._PAGES] = {entry.entry_id: "proxon"}
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "tiles"})
    assert (await client.receive_json())["success"]
    assert Panel.config["look"] == "tiles" and Panel.config["_panel_custom"] == {"name": "proxon-panel"}


async def test_wrong_values_and_non_admins_are_refused(hass: HomeAssistant, device, hass_ws_client, hass_read_only_access_token) -> None:
    entry = await setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "neon"})
    msg = await client.receive_json()
    assert not msg["success"] and "panel_look" not in entry.options
    user = await hass_ws_client(hass, hass_read_only_access_token)
    await user.send_json_auto_id({"type": "proxon_control/look", "look": "soft"})
    msg = await user.receive_json()
    assert not msg["success"] and msg["error"]["code"] == "unauthorized" and "panel_look" not in entry.options


async def test_the_options_dialog_keeps_the_look(hass: HomeAssistant, device) -> None:
    """The look is no longer in the integration's options dialog, and saving the dialog doesn't lose it."""
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={"panel_look": "tiles", "tiles_accent": "rose", "scan_interval": 10})
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    fields = {str(k) for k in flow["data_schema"].schema}
    assert not fields & {"panel_look", "tiles_layout", "tiles_size", "tiles_accent"}
    result = await hass.config_entries.options.async_configure(flow["flow_id"], {"scan_interval": 20})
    await hass.async_block_till_done()  # saving reloads the integration in the background: wait for it to finish
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["panel_look"] == "tiles" and entry.options["tiles_accent"] == "rose" and entry.options["scan_interval"] == 20


async def test_without_a_loaded_unit_the_command_says_so(hass: HomeAssistant, hass_ws_client) -> None:
    from custom_components.proxon_control.look import async_setup_look

    async_setup_look(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "soft"})
    msg = await client.receive_json()
    assert not msg["success"] and msg["error"]["code"] == "not_loaded"


async def test_the_retired_look_mist_becomes_the_desk(hass: HomeAssistant, device, hass_ws_client) -> None:
    """1.2.6b1's "Nebel" (mist) is gone: a page set to it shows the control desk, and choosing it on an old page gives the desk."""
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "panel_look": "mist"})
    assert P.panel_config(hass, entry)["look"] == "desk"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "glass"})
    assert (await client.receive_json())["success"]
    # a page still open from 1.2.6b1 offers "Nebel": choosing it gives the control desk, not an error
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "mist"})
    msg = await client.receive_json()
    assert msg["success"] and msg["result"]["look"] == "desk" and entry.options["panel_look"] == "desk"


async def test_the_retired_glass_becomes_the_relief(hass: HomeAssistant, device, hass_ws_client) -> None:
    """"Liquid Glass" (until 2.2.0) is gone: whoever had it gets the relief, also when an old page still asks for it."""
    entry = await setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "panel_look": "glass"})
    assert P.panel_config(hass, entry)["look"] == "soft"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "proxon_control/look", "look": "glass"})
    msg = await client.receive_json()
    assert msg["success"] and msg["result"]["look"] == "soft" and "panel_look" not in entry.options
