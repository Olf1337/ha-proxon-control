"""1.2.7: values from Proxon's Modbus list "FWT2.0 ver2 - für Kunden": the real suction gas (T11), the evaporator's icing
(its air pressure difference against the defrost threshold), the defrost and supply air settings; bypass and the room
panels' temperature correction written like the other settings (object 0, 2 x Modbus address + 10)."""
from __future__ import annotations

from homeassistant.core import HomeAssistant

from custom_components.proxon_control import registers as R

from .test_comfort import set_raw
from .test_integration import eid, no_entity, setup


def test_write_addresses_follow_the_modbus_list() -> None:
    # holding register h is written to object 0, address 2h + 10 (as Betriebsart 4x0016 -> 42)
    for key, holding in (("Betriebsart", 16), ("BypassMinFrischluft", 19), ("BypassHysterese", 102), ("NBE0Korrektur", 458),
                         ("NBE1Korrektur", 190), ("NBE3Korrektur", 192)):
        assert R.BY_KEY[key].write == (0, 2 * holding + 10), key
    # the unit refuses its clock and the key lock over the network (NO_ACCESS): not written
    assert all(R.BY_KEY[k].write is None for k in R.CLOCK_KEYS)
    assert R.BY_KEY["NBE1Tastensperre"].write is None
    # no two values share a write address
    writes = [g.write for g in R.REGISTERS if g.write]
    assert len(writes) == len(set(writes))


async def test_icing_and_settings(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    # as on a real unit: 5.14 Pa over the evaporator, a defrost from 20.66 Pa; suction gas 0.24 °C, after the condenser 52.2 °C
    set_raw(device, AbtauDruck=514, AbtauSchwelle=2066, T11Sauggas=24, T14Sauggas=5220, UeberhitzungIst=539,
            AbtauEndeTemperatur=550, AbtauSperrzeit=20, ZuluftMaxTemperatur=5000, BypassMinFrischluft=1200)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert float(hass.states.get(eid(hass, "sensor", "Vereisung")).state) == 25
    assert float(hass.states.get(eid(hass, "sensor", "T11Sauggas")).state) == 0.24
    assert float(hass.states.get(eid(hass, "sensor", "UeberhitzungIst")).state) == 5.39
    assert float(hass.states.get(eid(hass, "sensor", "AbtauEndeTemperatur")).state) == 5.5
    assert float(hass.states.get(eid(hass, "sensor", "ZuluftMaxTemperatur")).state) == 50.0
    # no threshold yet (fans off): no icing value
    set_raw(device, AbtauSchwelle=0)
    await entry.runtime_data.async_refresh()
    assert "Vereisung" not in entry.runtime_data.data


def test_the_t300s_defrost_limit() -> None:
    limit = lambda air, warm=-15.0, cold=-24.0: R.t300_defrost_limit({"T300VorVerdampfer": air, "T300AbtauStart2": warm, "T300AbtauStart15": cold})  # noqa: E731
    assert (limit(4.0), limit(-2.0), limit(-8.5), limit(-15.0), limit(-20.0)) == (-15.0, -15.0, -19.5, -24.0, -24.0)
    assert limit(None) is None and limit(4.0, None) is None and limit(4.0, -15.0, -100.0) is None and limit(4.0, 5.0) is None


async def test_the_evaporator_tells_its_defrost_limit(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    evaporator = eid(hass, "sensor", "T300Verdampfer")
    assert hass.states.get(evaporator).attributes["defrost_below"] == -17.1  # -5.1 °C before it
    set_raw(device, T300AbtauStart2=0)  # no T300, or one without the setting
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(evaporator).attributes["defrost_below"] is None


async def test_bypass_and_correction_written(hass: HomeAssistant, device) -> None:
    await setup(hass)
    device.writes.clear()
    await hass.services.async_call("number", "set_value", {"entity_id": eid(hass, "number", "BypassMinFrischluft"), "value": 13.5}, blocking=True)
    assert device.writes[-1] == {"obj": 0, "address": 48, "value": 1350}
    await hass.services.async_call("number", "set_value", {"entity_id": eid(hass, "number", "NBE0Korrektur"), "value": -0.7}, blocking=True)
    assert device.writes[-1] == {"obj": 0, "address": 926, "value": (-70) % 65536}


async def test_preheater_and_hour_counters(hass: HomeAssistant, device) -> None:
    entry = await setup(hass)
    set_raw(device, T8NachVorwaerme=-150, VorwaermeAktiv=1)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert float(hass.states.get(eid(hass, "sensor", "T8NachVorwaerme")).state) == -1.5
    assert hass.states.get(eid(hass, "binary_sensor", "VorwaermeAktiv")).state == "on"


async def test_filter_shutdown_countdown(hass: HomeAssistant, device) -> None:
    from homeassistant.helpers import issue_registry as ir

    entry = await setup(hass)
    issues = ir.async_get(hass)
    # 6 months set, 100 h left: no countdown, the usual "change soon" notice
    set_raw(device, FilterStandzeit=6, LaufzeitFilter=(6 * R.HOURS_PER_MONTH - 100) // 2)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert "FilterAbschaltungTage" not in entry.runtime_data.data
    assert hass.states.get(eid(hass, "sensor", "FilterAbschaltungTage")).state == "unknown"
    assert issues.async_get_issue("proxon_control", f"filter_change_{entry.entry_id}").translation_key == "filter_change"
    # 10 days over the lifetime: 11 days until the unit stops, a warning; 16 days over: 5 days, an error
    for over_days, left, severity in ((10, 11, ir.IssueSeverity.WARNING), (16, 5, ir.IssueSeverity.ERROR)):
        set_raw(device, LaufzeitFilter=(6 * R.HOURS_PER_MONTH + over_days * 24) // 2)
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert float(hass.states.get(eid(hass, "sensor", "FilterAbschaltungTage")).state) == left
        issue = issues.async_get_issue("proxon_control", f"filter_change_{entry.entry_id}")
        assert (issue.translation_key, issue.severity, issue.translation_placeholders) == ("filter_overdue", severity, {"unit": "Proxon", "days": str(left)})
    # far over: never below 0
    set_raw(device, LaufzeitFilter=(6 * R.HOURS_PER_MONTH + 40 * 24) // 2)
    await entry.runtime_data.async_refresh()
    assert entry.runtime_data.data["FilterAbschaltungTage"] == 0
    # the unit's own reminder before our count ends: the full grace period
    set_raw(device, LaufzeitFilter=(6 * R.HOURS_PER_MONTH - 50) // 2, **{R.fault_key(R.MAIN_FILTER_BIT[0]): R.MAIN_FILTER_BIT[1]})
    await entry.runtime_data.async_refresh()
    assert entry.runtime_data.data["FilterAbschaltungTage"] == R.FILTER_GRACE_DAYS

async def test_heating_only_unit_has_no_cooling(hass: HomeAssistant, device) -> None:
    set_raw(device, GeraeteTyp=0)
    entry = await setup(hass)
    assert eid(hass, "sensor", "StundenKompressorHeizen")
    assert no_entity(hass, "sensor", "StundenKompressorKuehlen")
    assert no_entity(hass, "switch", "GlobalKuehlungFreigabe")
    assert not entry.runtime_data.comfort.pvcool.supported


def test_t300_hour_counters_from_a_real_unit() -> None:
    # two diagnostics of one unit 13.5 h apart: the hot-water heat pump ran 4.7 h between them; the low word counts seconds
    # up to 7200 (all seen values stay below), then the high word steps by one (2 hours)
    g = R.BY_KEY["T300StundenKompressor"]

    def read(low: int, high: int) -> float:
        return R.parse_values([g], {"response": {"data": [{"value": low}, {"value": high}]}})[g.key]

    before, after = read(1826, 8421), read(4302, 8423)
    assert before == 16842.5 and round(after - before, 1) == 4.7


def test_day_points_keep_defrosts_and_heat_recovery() -> None:
    from datetime import datetime, timedelta

    from custom_components.proxon_control.heat import HeatTracker, heat_now, recovery_trend

    tr, t0 = HeatTracker(), datetime(2026, 12, 10, 8, 0)
    vals = {"T3Frischluft": 2.0, "T12VorKondensator": 16.0, "T1Zuluft": 30.0, "T7Abluft": 22.0, "IstLuefterstufe": 2, "Betriebsart": 2,
            "LeistungKompressor": 600.0, "LeistungLueftung": 50.0, "DrehzahlKompressor": 4000.0}
    for i in range(40):  # running: COP and defrosts; no heat recovery while the compressor runs
        now = t0 + timedelta(minutes=5 * i)
        v = {**vals, "AbtauenStartsHeute": float(i // 8), "AbtauenLaufzeitHeute": i / 80, "AbtauenEnergieHeute": i / 100}
        tr.update(heat_now(v, {}), v, now, price_ct=30.0)
    idle = {**vals, "DrehzahlKompressor": 0.0, "LeistungKompressor": 0.0, "T1Zuluft": 17.0}
    for i in range(12):  # standing: heat recovery (17-2)/(22-2) = 75 %
        tr.update(heat_now(idle, {}), {**idle, "AbtauenStartsHeute": 4.0, "AbtauenEnergieHeute": 0.39}, t0 + timedelta(hours=4, minutes=5 * i), price_ct=30.0)
    tr.update({}, idle, datetime(2026, 12, 11, 0, 5))  # midnight closes the day
    day = tr.days[-1]
    assert (day["thaw"], day["thaw_kwh"], day["rec"]) == (4, 0.39, 75.0) and day["cop"] is not None
    assert day["thaw_ct"] == 11.7  # 0.39 kWh x 30 ct
    # trend: a good month, then a week 6 points lower
    days = [{"d": f"2026-11-{i:02d}", "rec": 75.0} for i in range(1, 29)] + [{"d": f"2026-12-{i:02d}", "rec": 69.0} for i in range(1, 8)]
    assert recovery_trend(days) == {"WaermerueckgewinnungWoche": 69.0, "WaermerueckgewinnungBest": 75.0}
    assert recovery_trend(days[:3])["WaermerueckgewinnungWoche"] is None


def test_legionella_counter_counts_wall_time() -> None:
    # the same unit 13.5 h apart: the counter rose by 13.6 h (low 6399 -> 5191 while the 2-hour steps went 307 -> 314)
    g = R.BY_KEY["T300LegionellenZaehler"]

    def read(low: int, high: int) -> float:
        return R.parse_values([g], {"response": {"data": [{"value": low}, {"value": high}]}})[g.key]

    assert read(5191, 314) == 629.4 and round(read(5191, 314) - read(6399, 307), 1) == 13.6
