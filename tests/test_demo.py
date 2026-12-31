"""Demo mode: a simulated unit to look at everything without one, and the switch to a real unit that leaves nothing behind."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.proxon_control import registers as R
from custom_components.proxon_control.api import AuthError, WriteNotAccepted
from custom_components.proxon_control.const import DOMAIN
from custom_components.proxon_control.demo import DemoApi, raw_words
from custom_components.proxon_control.panel import panel_config

TZ = timezone(timedelta(hours=1))


class Clock:
    def __init__(self, start: datetime) -> None:
        self.t = start

    def __call__(self) -> datetime:
        return self.t

    def run(self, api: DemoApi, minutes: int) -> dict:
        values: dict = {}
        for _ in range(minutes):
            self.t += timedelta(minutes=1)
            values = api.read()
        return values


# ---------------- the simulated unit ----------------


def test_words_decode_back_to_the_value() -> None:
    """What the demo stores is read back by the real decoding as the same value."""
    for key, value in (("T1Zuluft", -3.25), ("WarmwasserIstTemperatur", 47.5), ("SollWassertemperatur", 52.5), ("DruckVerdampfer", 2.875),
                       ("LaufzeitFilter", 1800.0), ("Betriebsstundenzaehler", 21840.0), ("NBE2OffsetTemperatur", -2.0)):
        g = R.BY_KEY[key]
        assert R.decode(g.conv, raw_words(g, value)[0]) == value, key
    name = R.BY_KEY["NBE1name"]
    assert R.decode_text(raw_words(name, "Küche")) == "Küche"
    hours = R.BY_KEY["T300StundenKompressor"]
    assert R.parse_values([hours], {"response": {"data": [{"value": w} for w in raw_words(hours, 6120.0)]}}) == {"T300StundenKompressor": 6120.0}


def test_a_reading_has_what_a_real_unit_gives() -> None:
    api = DemoApi(Clock(datetime(2026, 12, 7, 9, 0, tzinfo=TZ)))
    v = api.read()
    assert v["Verbindung"] == "demo" and v["Betriebsart"] == R.MODE_WINTER and v["IstLuefterstufe"] == 2
    assert {v[f"NBE{n}name"] for n in range(6)} == {"Wohnzimmer", "Küche", "Bad", "Schlafzimmer", "Kinderzimmer", "Büro"}
    assert [n for n in range(1, R.ROOM_COUNT) if v[f"NBE{n}Verbunden"]] == [1, 2, 3, 4, 5]
    assert -2 < v["T3Frischluft"] < 12 and 19 < v["T7Abluft"] < 24 and v["DrehzahlZuluft"] > 1500
    assert v["FilterRestStunden"] == 2520 and v["WarmwasserLadezustand"] > 50 and v["WarmwasserDuschminuten"] > 0
    assert v["UhrStunde"] == 9 and v["UhrTag"] == 7 and v["UhrWochentag"] == 1 and v["UhrJahr"] == 26
    assert not R.active_faults(v)
    assert len(api.read_schedule()) == len(R.SCHEDULE_KEYS)


def test_writes_are_taken_over_like_on_a_real_unit() -> None:
    clock = Clock(datetime(2026, 12, 7, 9, 0, tzinfo=TZ))
    api = DemoApi(clock)
    assert api.write("Luefterstufe", 3) == {"Luefterstufe": 3.0}
    assert api.read()["IstLuefterstufe"] == 3
    assert api.write("SollWassertemperatur", 52.5) == {"SollWassertemperatur": 52.5}
    assert api.write("NBE2OffsetTemperatur", -3) == {"NBE2OffsetTemperatur": -3.0}
    with pytest.raises(WriteNotAccepted):  # outside -3..+3: refused like a real unit
        api.write("NBE2OffsetTemperatur", 5)
    # the unit switched off: fans and heat pump stop, "Current operation" says off
    api.write("Betriebsart", R.MODE_OFF)
    off = api.read()
    assert off["DrehzahlZuluft"] == 0 and off["DrehzahlKompressor"] == 0 and off["AktuellerBetrieb"] == 3
    # intensive ventilation runs at level 4 for its duration, then switches itself off
    api.write("Betriebsart", R.MODE_WINTER)
    got = api.write("Intensivlueftung", 1)
    assert got["Intensivlueftung"] == 1 and got["IntensivlueftungsRestDauer"] == 30
    assert clock.run(api, 10)["IstLuefterstufe"] == 4
    after = clock.run(api, 25)
    assert after["Intensivlueftung"] == 0 and after["IstLuefterstufe"] == 3


def test_the_installation_lives() -> None:
    """Over a day: the heat pump cycles, the hot water is heated and used for showers, the filters age."""
    clock = Clock(datetime(2026, 12, 7, 0, 0, tzinfo=TZ))
    api = DemoApi(clock)
    seen = {"hp": set(), "relay": set(), "mid": [], "op": set()}
    start = api.read()
    for _ in range(24 * 60 // 5):
        v = clock.run(api, 5)
        seen["hp"].add(v["DrehzahlKompressor"] > 0)
        seen["relay"].add(v["T300RelaisKompressor"])
        seen["mid"].append(v["WarmwasserIstTemperatur"])
        seen["op"].add(v["AktuellerBetrieb"])
    assert seen["hp"] == {True, False} and seen["relay"] == {0.0, 1.0} and seen["op"] == {0.0, 1.0}
    assert 30 < min(seen["mid"]) < max(seen["mid"]) <= 47.5
    assert v["FilterRestStunden"] < start["FilterRestStunden"] - 20
    # with heating off (summer mode) the heat pump stays off
    api.write("Betriebsart", R.MODE_SUMMER)
    assert all(clock.run(api, 5)["DrehzahlKompressor"] == 0 for _ in range(20))


def test_a_day_of_the_demo_passes_the_health_check() -> None:
    """The page warns from 20 compressor starts a day and from 1.5 defrosts an hour of running; the demo stays below both."""
    clock = Clock(datetime(2026, 12, 7, 0, 0, tzinfo=TZ))
    api = DemoApi(clock)
    starts = thaws = minutes = 0
    hp = thaw = True  # what runs at midnight isn't a start
    for _ in range(24 * 60):
        v = clock.run(api, 1)
        runs, thawing = v["DrehzahlKompressor"] > 0, v["Magnetventil"] == 1
        starts, thaws, minutes = starts + (runs and not hp), thaws + (thawing and not thaw), minutes + runs
        hp, thaw = runs, thawing
    assert 10 <= starts < 20
    assert 0 < thaws <= 1.5 * minutes / 60


def test_a_long_pause_is_not_simulated_in_one_jump() -> None:
    clock = Clock(datetime(2026, 12, 7, 12, 0, tzinfo=TZ))
    api = DemoApi(clock)
    before = api.read()["FilterRestStunden"]
    clock.t += timedelta(days=3)  # Home Assistant was stopped
    assert before - api.read()["FilterRestStunden"] <= 0.2


# ---------------- setup, entities, page ----------------


async def _setup_demo(hass: HomeAssistant) -> MockConfigEntry:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] is FlowResultType.MENU and "demo" in result["menu_options"]
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "demo"})
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "demo"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY and result["title"] == "Proxon Demo"
    await hass.async_block_till_done()
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert entry.state is ConfigEntryState.LOADED and entry.unique_id == "demo" and entry.data == {"connection": "demo"}
    return entry


async def test_demo_setup_names_everything_demo(hass: HomeAssistant) -> None:
    entry = await _setup_demo(hass)
    ids = [e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)]
    assert len(ids) > 100 and all("proxon_demo" in i for i in ids), [i for i in ids if "proxon_demo" not in i][:5]
    devices = [d.name for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)]
    assert "Proxon Demo" in devices and "Proxon Demo Bad" in devices and all(n.startswith("Proxon Demo") for n in devices)
    reg = er.async_get(hass)
    supply = reg.async_get_entity_id("sensor", DOMAIN, "demo_T1Zuluft")
    assert supply == "sensor.proxon_demo_supply_air_temperature" and float(hass.states.get(supply).state) > 10
    path = reg.async_get_entity_id("sensor", DOMAIN, "demo_Antwortzeit_path")
    assert hass.states.get(path).state == "demo"
    link = hass.states.get(reg.async_get_entity_id("sensor", DOMAIN, "demo_HeimnetzWiederholt"))
    assert link.attributes["level"] == "good" and link.attributes["requests"] > 1000 and 0 < float(link.state) < 1
    assert panel_config(hass, entry)["demo"] is True
    # changing something works as with a real unit
    level = reg.async_get_entity_id("number", DOMAIN, "demo_Luefterstufe")
    await hass.services.async_call("number", "set_value", {"entity_id": level, "value": 3}, blocking=True)
    await hass.async_block_till_done()
    assert float(hass.states.get(level).state) == 3
    # a second demo is refused (a real unit beside it is not)
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    again = await hass.config_entries.flow.async_configure(again["flow_id"], {"next_step_id": "demo"})
    assert again["type"] is FlowResultType.ABORT


async def test_options_of_the_demo_have_no_connection_fields(hass: HomeAssistant) -> None:
    entry = await _setup_demo(hass)
    form = await hass.config_entries.options.async_init(entry.entry_id)
    assert "mode" not in form["data_schema"].schema and "local_host" not in form["data_schema"].schema


# ---------------- the switch to a real unit ----------------


async def _reconfigure(hass: HomeAssistant, entry) -> dict:
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id})


async def _demo_with_traces(hass: HomeAssistant) -> tuple[MockConfigEntry, list[str]]:
    """A demo that was used: settings changed, stores written."""
    entry = await _setup_demo(hass)
    hass.config_entries.async_update_entry(entry, options={
        "panel_look": "tiles", "tiles_accent": "blue", "shower_temperature": 42.0, "upper_floor_rooms": ["3"], "read_only": True,
        "scan_interval": 30,
    })
    await hass.async_block_till_done()
    for name in ("runtime", "energy", "comfort", "holiday"):
        await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.{name}").async_save({"demo": True})
    ids = [e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)]
    return entry, ids


async def test_switching_to_the_real_unit_leaves_nothing_of_the_demo(hass: HomeAssistant, device) -> None:
    entry, demo_ids = await _demo_with_traces(hass)
    hass.config.components.add("recorder")  # as on a real installation: history and statistics are removed too
    recorder = MagicMock()
    purge = AsyncMock()
    hass.services.async_register("recorder", "purge_entities", purge)
    result = await _reconfigure(hass, entry)
    assert result["type"] is FlowResultType.MENU and result["step_id"] == "reconfigure_demo"
    assert result["menu_options"] == ["direct", "bridge"]
    form = await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "direct"})
    assert form["type"] is FlowResultType.FORM and form["step_id"] == "direct"
    with patch("homeassistant.components.recorder.get_instance", return_value=recorder):
        done = await hass.config_entries.flow.async_configure(form["flow_id"], {"device_id": "ABC123", "password": "secret", "mode": "auto"})
        await hass.async_block_till_done()
    assert done["type"] is FlowResultType.ABORT and done["reason"] == "demo_switched"
    # the entry is the real unit now
    assert entry.unique_id == "abc123" and entry.title == "Proxon ABC123" and entry.data["connection"] == "direct"
    assert entry.state is ConfigEntryState.LOADED
    # only the look stayed
    assert dict(entry.options) == {"panel_look": "tiles", "tiles_accent": "blue"}
    # no demo entity, device, store or history left
    reg = er.async_get(hass)
    ids = [e.entity_id for e in er.async_entries_for_config_entry(reg, entry.entry_id)]
    assert ids and not any("demo" in i for i in ids)
    assert not any(hass.states.get(i) for i in demo_ids)
    assert not any("Demo" in (d.name or "") for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id))
    assert reg.async_get_entity_id("sensor", DOMAIN, "abc123_T1Zuluft") == "sensor.proxon_supply_air_temperature"
    for name in ("energy", "comfort", "holiday"):
        assert (await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.{name}").async_load() or {}).get("demo") is None, name
    purged = purge.call_args.args[0].data
    assert purged["keep_days"] == 0 and set(purged["entity_id"]) == set(demo_ids)
    assert set(recorder.async_clear_statistics.call_args.args[0]) == set(demo_ids)
    assert panel_config(hass, entry)["demo"] is False


async def test_a_failed_login_keeps_the_demo(hass: HomeAssistant, device) -> None:
    entry, demo_ids = await _demo_with_traces(hass)
    result = await _reconfigure(hass, entry)
    form = await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "direct"})
    with patch("custom_components.proxon_control.api.HybridApi.test", side_effect=AuthError("bad")):
        bad = await hass.config_entries.flow.async_configure(form["flow_id"], {"device_id": "abc123", "password": "wrong", "mode": "auto"})
    assert bad["type"] is FlowResultType.FORM and bad["errors"] == {"base": "invalid_auth"}
    assert entry.unique_id == "demo" and entry.data == {"connection": "demo"} and entry.state is ConfigEntryState.LOADED
    assert entry.options["shower_temperature"] == 42.0
    assert len(demo_ids) > 100 and hass.states.get("sensor.proxon_demo_supply_air_temperature") is not None
    assert (await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.holiday").async_load()) == {"demo": True}


async def test_switching_to_a_bridge(hass: HomeAssistant) -> None:
    entry, _ = await _demo_with_traces(hass)
    result = await _reconfigure(hass, entry)
    form = await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "bridge"})
    assert form["step_id"] == "bridge"
    with patch("custom_components.proxon_control.config_flow.BridgeApi.test"), \
         patch("custom_components.proxon_control.async_setup_entry", return_value=True):
        done = await hass.config_entries.flow.async_configure(form["flow_id"], {"host": "nas.local", "port": 8765, "token": ""})
        await hass.async_block_till_done()
    assert done["reason"] == "demo_switched"
    assert entry.data == {"connection": "bridge", "host": "nas.local", "port": 8765} and entry.unique_id == "bridge-nas.local-8765"
    assert entry.title == "Proxon (Bridge)" and dict(entry.options) == {"panel_look": "tiles", "tiles_accent": "blue"}
    assert not er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)


async def test_a_normal_setup_is_not_affected(hass: HomeAssistant, device) -> None:
    """Without a demo, setting up with Device ID + password creates a new entry as before."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    form = await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "direct"})
    done = await hass.config_entries.flow.async_configure(form["flow_id"], {"device_id": "abc123", "password": "secret", "mode": "auto"})
    assert done["type"] is FlowResultType.CREATE_ENTRY and done["result"].unique_id == "abc123"


async def test_deleting_the_demo_forgets_its_history(hass: HomeAssistant) -> None:
    entry, demo_ids = await _demo_with_traces(hass)
    hass.config.components.add("recorder")
    recorder, purge = MagicMock(), AsyncMock()
    hass.services.async_register("recorder", "purge_entities", purge)
    with patch("homeassistant.components.recorder.get_instance", return_value=recorder):
        assert await hass.config_entries.async_remove(entry.entry_id)
        await hass.async_block_till_done()
    assert set(purge.call_args.args[0].data["entity_id"]) == set(demo_ids)
    assert set(recorder.async_clear_statistics.call_args.args[0]) == set(demo_ids)
    assert await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.holiday").async_load() is None
    assert not er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)


async def test_deleting_a_real_unit_keeps_its_history(hass: HomeAssistant, device) -> None:
    """Only the demo's history is removed; a real unit's stays when its entry is deleted (as Home Assistant does it)."""
    from .test_integration import setup

    entry = await setup(hass)
    hass.config.components.add("recorder")
    purge = AsyncMock()
    hass.services.async_register("recorder", "purge_entities", purge)
    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    purge.assert_not_called()
