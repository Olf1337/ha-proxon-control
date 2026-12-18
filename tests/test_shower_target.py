"""1.1: the hot-water target said as a shower reserve, and the switch that lets the page "Proxon" set it that way."""
from __future__ import annotations

from homeassistant.core import HomeAssistant, State
from pytest_homeassistant_custom_component.common import mock_restore_cache

from custom_components.proxon_control import registers as R

from .test_integration import call, eid, setup


def test_shower_minutes_of_a_full_tank() -> None:
    assert R.shower_minutes_at(35) == 0.0  # too cold for the shower (4 K below it)
    assert R.shower_minutes_at(40) == 35.0  # as warm as the shower: 300 l as they are
    assert R.shower_minutes_at(41) == 35.0
    assert R.shower_minutes_at(55) == 55.0


def test_lowest_target_for_each_step() -> None:
    lo, hi = R.SHOWER_TARGET_RANGE
    targets = {m: R.target_for_shower_minutes(m) for m in range(lo, hi + 1, 5)}
    assert targets == {35: 41.0, 40: 42.0, 45: 46.0, 50: 50.0, 55: 54.0}
    for minutes, target in targets.items():
        assert R.shower_minutes_at(target) >= minutes  # holds them ...
        assert target == 41 or R.shower_minutes_at(target - 1) < minutes  # ... and is the lowest that does
    assert R.target_for_shower_minutes(90) == 55.0  # never above the highest water target
    assert R.target_for_shower_minutes(0) == 41.0  # never at or below the shower's own temperature


async def test_setting_the_shower_reserve_writes_the_water_target(hass: HomeAssistant, device) -> None:
    await setup(hass)  # water target 34 °C: too cold for a shower
    number = eid(hass, "number", "DuschvorratSoll")
    st = hass.states.get(number)
    assert st.state == "0.0" and st.attributes["min"] == 35 and st.attributes["max"] == 55 and st.attributes["step"] == 5
    assert st.attributes["water_target"] == 34.0
    await call(hass, "number", "set_value", entity_id=number, value=45)
    await hass.async_block_till_done()
    assert device.writes[-1]["value"] == 460  # 46 °C, in tenths
    assert hass.states.get(number).state == "45.0"
    assert hass.states.get(eid(hass, "number", "SollWassertemperatur")).state == "46.0"


async def test_shower_mode_only_changes_the_page(hass: HomeAssistant, device) -> None:
    await setup(hass)
    switch = eid(hass, "switch", "DuschvorratModus")
    assert hass.states.get(switch).state == "off"
    before = len(device.writes)
    await call(hass, "switch", "turn_on", entity_id=switch)
    assert hass.states.get(switch).state == "on"
    await call(hass, "switch", "turn_off", entity_id=switch)
    assert hass.states.get(switch).state == "off"
    assert len(device.writes) == before  # nothing is written to the unit


async def test_shower_mode_survives_a_restart(hass: HomeAssistant, device) -> None:
    mock_restore_cache(hass, [State("switch.proxon_set_hot_water_as_shower_supply", "on")])
    await setup(hass)
    switch = eid(hass, "switch", "DuschvorratModus")
    assert switch == "switch.proxon_set_hot_water_as_shower_supply"
    assert hass.states.get(switch).state == "on"


async def test_no_shower_target_without_hot_water_module(hass: HomeAssistant, device) -> None:
    from .test_integration import no_entity
    device.raw = {k: v for k, v in device.raw.items() if k != (False, *R.BY_KEY["WarmwasserIstTemperatur"].read)}
    await setup(hass)
    assert no_entity(hass, "number", "DuschvorratSoll") and no_entity(hass, "switch", "DuschvorratModus")


# ---------------- 1.1.0: the household's own shower, "hot water low", the tile wall's options ----------------
def test_a_different_shower() -> None:
    # an economy shower head (6 l/min) at 38 °C: the same tank lasts longer
    assert R.shower_minutes({"WarmwasserIstTemperatur": 50.0, "WarmwasserUntenTemperatur": 48.0}, 38.0, 6.0) == 70.0  # 427 l at 6 l/min
    assert R.shower_target_range(38.0, 6.0) == (50.0, 80.0)
    target = R.target_for_shower_minutes(70, 38.0, 6.0)
    assert R.shower_minutes_at(target, 38.0, 6.0) >= 70 > R.shower_minutes_at(target - 1, 38.0, 6.0)
    assert R.shower_target_range() == (35.0, 55.0)  # the usual shower: unchanged


async def _configure(hass: HomeAssistant, entry, **changes):
    from homeassistant.data_entry_flow import FlowResultType
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(flow["flow_id"], {"scan_interval": 10, **changes})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    return result


async def test_shower_options_change_supply_and_target(hass: HomeAssistant, device) -> None:
    from custom_components.proxon_control import panel as P
    entry = await setup(hass)
    await _configure(hass, entry, shower_temperature=38, shower_flow=6)
    assert entry.options["shower_temperature"] == 38.0 and entry.options["shower_flow"] == 6.0
    st = hass.states.get(eid(hass, "number", "DuschvorratSoll"))
    assert (st.attributes["min"], st.attributes["max"]) == (50, 80)
    await call(hass, "number", "set_value", entity_id=eid(hass, "number", "DuschvorratSoll"), value=70)
    await hass.async_block_till_done()
    assert device.writes[-1]["value"] == 10 * R.target_for_shower_minutes(70, 38.0, 6.0)
    assert P.panel_config(hass, entry)["shower"] == {"temp": 38.0, "flow": 6.0}
    await _configure(hass, entry, shower_temperature=40, shower_flow=8)  # back to the usual: nothing kept
    assert "shower_temperature" not in entry.options and "shower_flow" not in entry.options


async def test_hot_water_low_follows_its_limit(hass: HomeAssistant, device) -> None:
    await setup(hass)  # middle 36 °C: no shower supply at all
    low, limit = eid(hass, "binary_sensor", "WarmwasserKnapp"), eid(hass, "number", "DuschvorratGrenze")
    assert hass.states.get(limit).state == "10.0"
    assert hass.states.get(low).state == "on" and hass.states.get(low).attributes["shower_minutes"] == 0
    await call(hass, "number", "set_value", entity_id=limit, value=0)
    assert hass.states.get(low).state == "off"  # nothing is below 0 minutes


async def test_hot_water_low_limit_survives_a_restart(hass: HomeAssistant, device) -> None:
    from pytest_homeassistant_custom_component.common import mock_restore_cache_with_extra_data
    mock_restore_cache_with_extra_data(hass, [(State("number.proxon_shower_supply_warn_below", "0"), {
        "native_value": 0.0, "native_min_value": 0, "native_max_value": 60, "native_step": 5, "native_unit_of_measurement": "min"})])
    await setup(hass)
    assert eid(hass, "number", "DuschvorratGrenze") == "number.proxon_shower_supply_warn_below"
    assert hass.states.get("number.proxon_shower_supply_warn_below").state == "0.0"
    assert hass.states.get(eid(hass, "binary_sensor", "WarmwasserKnapp")).state == "off"


def test_a_tank_still_charging_has_water_at_the_top() -> None:
    """1.2.1: middle 41.5 °C, bottom 36.7 °C, target 45 °C, showering at 42 °C - the top is warmer than the middle, so there
    is some shower supply (before: 0 minutes next to "250 l warm water")."""
    charging = {"WarmwasserIstTemperatur": 41.5, "WarmwasserUntenTemperatur": 36.7, "SollWassertemperatur": 45.0}
    assert R.tank_layers(charging) == [(75.0, 45.0), (75.0, 41.5), (150.0, 36.7)]
    assert R.shower_minutes(charging, 42, 8) == 15.0  # 82.5 l from the top, 75 l of 41.5 °C as they are
    assert R.hot_liters(charging, 42) == 150.0
    # the top is never guessed above the target, nor below the middle
    assert R.tank_layers({**charging, "WarmwasserUntenTemperatur": 20.0})[0][1] == 45.0
    assert R.tank_layers({**charging, "WarmwasserUntenTemperatur": 50.0})[0][1] == 41.5
    hot = {"WarmwasserIstTemperatur": 50.0, "WarmwasserUntenTemperatur": 44.0, "SollWassertemperatur": 45.0}
    assert R.tank_layers(hot)[0][1] == 50.0
    # without a target: no warmer than the middle; without sensors: nothing
    assert R.tank_layers({"WarmwasserIstTemperatur": 41.5, "WarmwasserUntenTemperatur": 36.7})[0][1] == 41.5
    assert R.tank_layers({}) is None and R.hot_liters({}) is None and R.shower_minutes({}) is None
    # 1.2.2: a mixed tank just below the shower is not empty (was 0 l / 0 min); 3 K below it is
    mixed = {"WarmwasserIstTemperatur": 41.7, "WarmwasserUntenTemperatur": 41.6, "SollWassertemperatur": 45.0}
    assert R.hot_liters(mixed, 42) == 300.0 and R.shower_minutes(mixed, 42, 8) == 35.0
    cold = {"WarmwasserIstTemperatur": 37.9, "WarmwasserUntenTemperatur": 37.8, "SollWassertemperatur": 45.0}
    assert R.hot_liters(cold, 42) == 0.0 and R.shower_minutes(cold, 42, 8) == 0.0
    # in between it fades out instead of jumping from 300 l to nothing
    fading = {"WarmwasserIstTemperatur": 39.0, "WarmwasserUntenTemperatur": 39.0, "SollWassertemperatur": 45.0}
    assert R.hot_liters(fading, 42) == 150.0 and R.shower_minutes(fading, 42, 8) == 15.0
    steps = [R.hot_liters({**fading, "WarmwasserIstTemperatur": x / 10, "WarmwasserUntenTemperatur": x / 10}, 42) for x in range(370, 430)]
    assert steps == sorted(steps) and max(b - a for a, b in zip(steps, steps[1:])) <= 20
    # a tank at one temperature throughout: the same as before
    assert R.hot_liters({"WarmwasserIstTemperatur": 50.0, "WarmwasserUntenTemperatur": 50.0}) == 300.0
    assert R.shower_minutes_at(41) == 35.0


async def test_shower_supply_says_its_hot_litres(hass: HomeAssistant, device) -> None:
    await setup(hass)
    entry = hass.config_entries.async_entries("proxon_control")[0]
    data = entry.runtime_data.data
    st = hass.states.get(eid(hass, "sensor", "WarmwasserDuschminuten"))
    assert st.attributes["hot_liters"] == R.hot_liters(data, entry.runtime_data.shower[0]) is not None


async def test_shower_temperature_and_flow_as_entities(hass: HomeAssistant, device) -> None:
    """How the household showers can be set on the page too (number entities), not only under Configure."""
    entry = await setup(hass)
    coord = entry.runtime_data
    temp, flow = eid(hass, "number", "DuschTemperatur"), eid(hass, "number", "DuschDurchfluss")
    assert float(hass.states.get(temp).state) == 40.0 and float(hass.states.get(flow).state) == 8.0
    await call(hass, "number", "set_value", entity_id=temp, value=42)
    await call(hass, "number", "set_value", entity_id=flow, value=6)
    await hass.async_block_till_done()
    assert entry.options["shower_temperature"] == 42.0 and entry.options["shower_flow"] == 6.0
    assert coord.shower == (42.0, 6.0) and entry.state.value == "loaded"  # no reload
    minutes = float(hass.states.get(eid(hass, "sensor", "WarmwasserDuschminuten")).state)
    assert minutes == R.shower_minutes(coord.data, 42.0, 6.0)
    st = hass.states.get(eid(hass, "number", "DuschvorratSoll"))  # the target's range follows at once
    assert (st.attributes["min"], st.attributes["max"]) == R.shower_target_range(42.0, 6.0)
    await call(hass, "number", "set_value", entity_id=temp, value=40)
    await call(hass, "number", "set_value", entity_id=flow, value=8)
    assert "shower_temperature" not in entry.options and "shower_flow" not in entry.options  # the usual: nothing kept
    # before any reading: the setting is kept, but no reading is made up
    data, coord.data = coord.data, None
    coord.set_shower(temp=41)
    assert coord.data is None and coord.shower == (41.0, 8.0) and entry.options["shower_temperature"] == 41.0
    coord.data = data


def test_hot_water_full_at() -> None:
    """While it heats: the middle temperature's rise carried on to the target; nothing too early, falling or reached."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    from custom_components.proxon_control.coordinator import water_full_at

    now = dt_util.utcnow()
    rising = [(now - timedelta(minutes=m), 40.0 + (20 - m) * 0.1) for m in range(20, -1, -2)]  # 0.1 K a minute, now 42 °C
    when = water_full_at(rising, 45.0, now)
    assert when is not None and abs((when - now).total_seconds() - 30 * 60) < 60  # 3 K at 0.1 K/min: half an hour
    assert water_full_at(rising[-5:], 45.0, now) is None  # only 8 minutes seen
    # as a real unit loads with its heat pump: the middle 0.03 K a minute, in steps of 0.1 K, sampled every minute
    real = [(now - timedelta(minutes=m), round(42.0 + (45 - m) * 0.03, 1)) for m in range(45, -1, -1)]  # now 43.4 °C
    when = water_full_at(real, 47.0, now)
    assert when is not None and 100 < (when - now).total_seconds() / 60 < 140  # 3.6 K at 0.03 K/min: about two hours
    assert water_full_at([(t, 42.0) for t, _ in rising], 45.0, now) is None  # not rising
    assert water_full_at(rising, 41.0, now) is None and water_full_at(rising, None, now) is None  # reached / no target
    assert water_full_at([(t, 40.0 + (20 - m) * 0.06 / 60) for (t, _), m in zip(rising, range(20, -1, -2))], 45.0, now) is None  # crawling


async def test_hot_water_full_at_sensor(hass: HomeAssistant, device) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await setup(hass)
    coord = entry.runtime_data
    sensor = eid(hass, "sensor", "WarmwasserVollUm")
    now = dt_util.utcnow()
    data = {"T300RelaisKompressor": 1.0, "SollWassertemperatur": 45.0}
    coord._water_rise.clear()  # the readings at setup (the test unit's heat pump runs) don't belong to this rise
    for m in range(20, -1, -2):
        out = coord.water_full({**data, "WarmwasserIstTemperatur": 40.0 + (20 - m) * 0.1}, now - timedelta(minutes=m))
    assert "WarmwasserVollUm" in out
    assert coord.water_full({**data, "T300RelaisKompressor": 0.0, "WarmwasserIstTemperatur": 42.0}, now) == {}  # stopped: forgotten
    assert hass.states.get(sensor) is not None


async def test_hot_water_full_at_says_why_and_bridges_a_pause(hass: HomeAssistant, device) -> None:
    """The sensor's attributes say why "full at" is empty; a short pause of the relay keeps what was seen."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await setup(hass)
    coord = entry.runtime_data
    coord._water_rise.clear()
    now = dt_util.utcnow()
    on = {"T300RelaisKompressor": 1.0, "SollWassertemperatur": 47.0}
    coord.water_full({**on, "WarmwasserIstTemperatur": 42.0}, now - timedelta(minutes=30))
    assert coord.water_info["reason"] == "too_short"
    coord.water_full({**on, "WarmwasserIstTemperatur": 42.3}, now - timedelta(minutes=20))
    # the relay off for 3 minutes (a pause, or a reading without it): what was seen stays
    coord.water_full({**on, "T300RelaisKompressor": 0.0, "WarmwasserIstTemperatur": 42.4}, now - timedelta(minutes=17))
    assert coord.water_info["reason"] == "not_heating" and coord.water_info["samples"] == 2
    coord.water_full({**on, "WarmwasserIstTemperatur": 42.6}, now - timedelta(minutes=10))
    out = coord.water_full({**on, "WarmwasserIstTemperatur": 42.9}, now)
    assert "WarmwasserVollUm" in out and coord.water_info["reason"] == "ok" and coord.water_info["rise_per_min"] == 0.03
    # off for longer than the pause: a new heating starts from nothing
    coord.water_full({**on, "T300RelaisKompressor": 0.0, "WarmwasserIstTemperatur": 43.0}, now + timedelta(minutes=20))
    assert not coord._water_rise
    coord.water_full({**on, "WarmwasserIstTemperatur": 47.5}, now + timedelta(minutes=21))
    await coord.async_refresh()
    await hass.async_block_till_done()
    assert "reason" in hass.states.get(eid(hass, "sensor", "WarmwasserVollUm")).attributes


async def test_full_at_after_a_shower_comes_from_how_the_unit_loads(hass: HomeAssistant, device) -> None:
    """A real unit (7 Dec): hot water drawn at 17:40, the middle falls from 47 to 43.9 °C, the bottom is at 23.4 °C, the heat
    pump runs. The middle doesn't rise, so the time comes from how fast the tank loads (its average of middle and bottom)."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await setup(hass)
    coord = entry.runtime_data
    coord._water_rise.clear()
    coord._water_avg.clear()
    now = dt_util.utcnow()
    on = {"T300RelaisKompressor": 1.0, "SollWassertemperatur": 47.0}
    out = {}
    for m, mid, bottom in ((50, 47.0, 40.0), (40, 46.0, 30.0), (30, 45.2, 26.0), (20, 44.6, 24.5), (10, 44.2, 23.8), (0, 43.9, 23.4)):
        out = coord.water_full({**on, "WarmwasserIstTemperatur": mid, "WarmwasserUntenTemperatur": bottom}, now - timedelta(minutes=m))
    assert coord.water_info["reason"] == "learned" and coord.water_info["estimated"] is True
    hours = (out["WarmwasserVollUm"] - now).total_seconds() / 3600
    assert 7 < hours < 8  # (47 - 2 - 33.65) K at 0.025 K a minute: about 7.6 hours
    # at the start of an ordinary loading (4:00: middle 42.1, bottom 38): about 3.3 hours - the real one was full around 7:30
    coord._water_rise.clear()
    coord._water_avg.clear()
    out = coord.water_full({**on, "WarmwasserIstTemperatur": 42.1, "WarmwasserUntenTemperatur": 38.0}, now)
    assert coord.water_info["reason"] == "learned" and 3.0 < (out["WarmwasserVollUm"] - now).total_seconds() / 3600 < 3.6
    # without the bottom's temperature nothing is guessed
    coord._water_rise.clear()
    coord._water_avg.clear()
    assert coord.water_full({**on, "WarmwasserIstTemperatur": 42.1}, now) == {} and coord.water_info["reason"] == "too_short"


async def test_the_unit_s_loading_is_learned_and_kept(hass: HomeAssistant, device) -> None:
    """While the middle rises as usual, the tank's average rise is learned; at "full" how far the average lags; both are kept
    with the runtime counters (across a restart)."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    from custom_components.proxon_control.coordinator import WATER_STORE_KEY

    entry = await setup(hass)
    coord = entry.runtime_data
    coord._water_rise.clear()
    coord._water_avg.clear()
    now = dt_util.utcnow()
    on = {"T300RelaisKompressor": 1.0, "SollWassertemperatur": 47.0}
    for m in range(40, -1, -5):  # a quicker unit: 0.05 K a minute, middle and bottom alike
        coord.water_full({**on, "WarmwasserIstTemperatur": 42 + (40 - m) * 0.05, "WarmwasserUntenTemperatur": 38 + (40 - m) * 0.05},
                         now - timedelta(minutes=m))
    assert coord.water_info["reason"] == "ok"
    learned = coord.water_learned["rate"] * 60
    assert 0.025 < learned < 0.05  # moved towards 0.05 K a minute
    coord.water_full({**on, "WarmwasserIstTemperatur": 47.2, "WarmwasserUntenTemperatur": 41.0}, now + timedelta(minutes=5))
    assert coord.water_info["reason"] == "reached" and coord.water_learned["lag"] > 2.0  # this unit's bottom lags more
    assert coord._runtime_dump()[WATER_STORE_KEY] == coord.water_learned
    # kept: a coordinator loading the store takes them over; nonsense is ignored
    await coord._runtime_store.async_save({WATER_STORE_KEY: {"rate": 0.04 / 60, "lag": 99}})
    coord.water_learned = {"rate": 1.0, "lag": 2.0}
    await coord.async_load_runtime()
    assert abs(coord.water_learned["rate"] - 0.04 / 60) < 1e-9 and coord.water_learned["lag"] == 2.0


async def test_full_at_shortly_before_full(hass: HomeAssistant, device) -> None:
    """A real unit (8 Dec): loading, middle 45.7 °C, bottom 45.4 °C, target 47 °C - the average is already where a full tank
    stands, but the middle still has 1.3 K to go: about 52 minutes."""

    from homeassistant.util import dt as dt_util

    entry = await setup(hass)
    coord = entry.runtime_data
    coord._water_rise.clear()
    coord._water_avg.clear()
    now = dt_util.utcnow()
    out = coord.water_full({"T300RelaisKompressor": 1.0, "SollWassertemperatur": 47.0, "WarmwasserIstTemperatur": 45.7,
                            "WarmwasserUntenTemperatur": 45.4}, now)
    assert coord.water_info["reason"] == "learned" and 45 < (out["WarmwasserVollUm"] - now).total_seconds() / 60 < 60


async def test_full_at_follows_the_bottom_where_the_bottom_stops_the_heat_pump(hass: HomeAssistant, device) -> None:
    """A user's unit (14 Dec): target 50 °C, the bottom 49.9 °C and rising, the middle 46.3 °C - the heat pump stops when the
    bottom gets there. "Full at" showed 19:48 (the middle's way to 50 °C); it has to follow the warmer bottom."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await setup(hass)
    coord = entry.runtime_data
    coord._water_rise.clear()
    coord._water_avg.clear()
    coord._water_low.clear()
    coord.water_learned.pop("sensor", None)
    now = dt_util.utcnow()
    on = {"T300RelaisKompressor": 1.0, "SollWassertemperatur": 50.0}
    out = {}
    for m in range(30, -1, -5):  # bottom 49.3 -> 49.9 (0.02 K a minute), middle 45.7 -> 46.3
        out = coord.water_full({**on, "WarmwasserIstTemperatur": 45.7 + (30 - m) * 0.02,
                                "WarmwasserUntenTemperatur": 49.3 + (30 - m) * 0.02}, now - timedelta(minutes=m))
    assert coord.water_info["reason"] == "ok" and coord.water_info["sensor"] == "bottom"
    assert (out["WarmwasserVollUm"] - now).total_seconds() / 60 < 10  # 0.1 K at 0.02 K a minute: 5 minutes, not two hours
    # at 50.0 °C it is full
    assert coord.water_full({**on, "WarmwasserIstTemperatur": 46.4, "WarmwasserUntenTemperatur": 50.0}, now + timedelta(minutes=5)) == {}
    assert coord.water_info["reason"] == "reached"
    # the heat pump stops there: learned, and kept
    coord.water_full({**on, "T300RelaisKompressor": 0.0, "WarmwasserIstTemperatur": 46.4, "WarmwasserUntenTemperatur": 50.0},
                     now + timedelta(minutes=6))
    assert coord.water_learned["sensor"] == 1.0 and coord._runtime_dump()["_water"]["sensor"] == 1.0
    coord.async_update_listeners()  # the sensor says it (the hot-water sheet shows it)
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "sensor", "WarmwasserVollUm")).attributes["stop_sensor"] == "bottom"
    # next time the bottom counts even while the middle is the warmer one (cold water came in after a shower)
    coord._water_rise.clear()
    coord._water_avg.clear()
    coord._water_low.clear()
    coord.water_full({**on, "WarmwasserIstTemperatur": 44.0, "WarmwasserUntenTemperatur": 30.0}, now + timedelta(hours=2))
    assert coord.water_info["sensor"] == "bottom"


async def test_the_middle_stays_where_the_middle_stops_the_heat_pump(hass: HomeAssistant, device) -> None:
    """Our unit: the middle reaches 47 °C, the bottom is about 4 K below, the heat pump stops - the middle is learned; a stop
    with neither (or both) at the target teaches nothing."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await setup(hass)
    coord = entry.runtime_data
    coord.water_learned.pop("sensor", None)
    now = dt_util.utcnow()
    on = {"T300RelaisKompressor": 1.0, "SollWassertemperatur": 47.0}
    off = {**on, "T300RelaisKompressor": 0.0}
    coord.water_full({**on, "WarmwasserIstTemperatur": 44.0, "WarmwasserUntenTemperatur": 40.0}, now)
    assert coord.water_info["sensor"] == "mid"
    coord.water_full({**off, "WarmwasserIstTemperatur": 44.0, "WarmwasserUntenTemperatur": 40.0}, now + timedelta(minutes=1))
    assert "sensor" not in coord.water_learned  # stopped early (by hand, the schedule): nothing learned
    coord.water_full({**on, "WarmwasserIstTemperatur": 47.0, "WarmwasserUntenTemperatur": 47.0}, now + timedelta(minutes=2))
    coord.water_full({**off, "WarmwasserIstTemperatur": 47.0, "WarmwasserUntenTemperatur": 47.0}, now + timedelta(minutes=3))
    assert "sensor" not in coord.water_learned  # both there: can't tell
    coord.water_full({**on, "WarmwasserIstTemperatur": 46.8, "WarmwasserUntenTemperatur": 43.0}, now + timedelta(minutes=4))
    coord.water_full({**off, "WarmwasserIstTemperatur": 47.0, "WarmwasserUntenTemperatur": 43.0}, now + timedelta(minutes=5))
    assert coord.water_learned["sensor"] == 0.0
    # the immersion heater alone keeps the middle and its own target, and teaches nothing
    coord.water_full({"T300RelaisHeizstab": 1.0, "Soll-E-Heizstab-Temperatur": 60.0, "WarmwasserIstTemperatur": 50.0,
                      "WarmwasserUntenTemperatur": 55.0}, now + timedelta(minutes=6))
    assert coord.water_info["sensor"] == "mid" and coord._water_last is None


async def test_full_at_is_shown_steady_and_rounded(hass: HomeAssistant, device) -> None:
    from datetime import UTC, datetime, timedelta

    entry = await setup(hass)
    coord = entry.runtime_data
    t0 = datetime(2026, 12, 18, 17, 0, 10, tzinfo=UTC)
    eta = datetime(2026, 12, 18, 18, 23, 40, tzinfo=UTC)
    full = {"WarmwasserVollUm": eta}
    assert coord.water_full_steady(full, t0) == {}  # the first time: not yet, it could flash up once
    assert coord.water_full_steady(full, t0 + timedelta(minutes=1)) == {} and coord.water_info.get("settling")
    shown = coord.water_full_steady(full, t0 + timedelta(minutes=2))["WarmwasserVollUm"]
    assert shown == datetime(2026, 12, 18, 18, 25, tzinfo=UTC)  # rounded to 5 minutes
    # one reading far off (a tap runs) doesn't move it: the middle of the last 10 minutes
    off = coord.water_full_steady({"WarmwasserVollUm": eta + timedelta(minutes=40)}, t0 + timedelta(minutes=3))
    assert off["WarmwasserVollUm"] == shown
    # nothing said: gone at once, and the next time waits again
    assert coord.water_full_steady({}, t0 + timedelta(minutes=4)) == {}
    assert coord.water_full_steady(full, t0 + timedelta(minutes=5)) == {}
    # shortly before full the rounding doesn't go into the past (18:22:20 would round to 18:20, which is over)
    coord.water_full_steady({}, t0)
    soon = {"WarmwasserVollUm": datetime(2026, 12, 18, 18, 22, 20, tzinfo=UTC)}
    now = datetime(2026, 12, 18, 18, 22, 10, tzinfo=UTC)
    coord.water_full_steady(soon, now - timedelta(minutes=2))
    assert coord.water_full_steady(soon, now)["WarmwasserVollUm"] == datetime(2026, 12, 18, 18, 25, tzinfo=UTC)
